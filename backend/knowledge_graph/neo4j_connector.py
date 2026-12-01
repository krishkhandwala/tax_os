"""
TaxOS External Neo4j AuraDB / Bolt Graph Connector
Provides optional drop-in synchronization and live Cypher querying against an external
Neo4j instance (such as Neo4j AuraDB Free or local Neo4j Desktop) via environment variables:
  NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
"""

import os
from typing import Dict, List, Any, Optional


class ExternalNeo4jConnector:
    """Connects to an external Neo4j database if credentials are configured in environment."""

    def __init__(self):
        self.uri = os.environ.get("NEO4J_URI", "").strip()
        self.user = os.environ.get("NEO4J_USER", "neo4j").strip()
        self.password = os.environ.get("NEO4J_PASSWORD", "").strip()
        self.driver = None
        self.connected = False
        self.status_message = "Not configured (Set NEO4J_URI & NEO4J_PASSWORD to enable external Neo4j AuraDB sync; KuzuDB embedded Cypher engine is active locally)."

        if self.uri and self.password:
            self._connect()

    def _connect(self):
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            self.connected = True
            self.status_message = f"Connected to external Neo4j at {self.uri}"
        except Exception as e:
            self.connected = False
            self.status_message = f"Neo4j connection failed: {e}"

    def sync_graph(self, nodes: Dict[str, Dict[str, Any]], edges: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not self.connected or not self.driver:
            return {"synced": False, "reason": self.status_message}

        with self.driver.session() as session:
            for node_id, n in nodes.items():
                session.run(
                    """
                    MERGE (p:Provision {node_id: $node_id})
                    SET p.node_type = $node_type,
                        p.title = $title,
                        p.effective_from = $effective_from,
                        p.authority = $authority,
                        p.precedence_rank = $precedence_rank,
                        p.description = $description
                    """,
                    node_id=node_id,
                    node_type=n.get("type", "SECTION"),
                    title=n.get("title", ""),
                    effective_from=n.get("effective_from", "1962-04-01"),
                    authority=n.get("authority", ""),
                    precedence_rank=int(n.get("precedence_rank", 2)),
                    description=n.get("description", "")
                )

            for e in edges:
                session.run(
                    """
                    MATCH (a:Provision {node_id: $src}), (b:Provision {node_id: $tgt})
                    MERGE (a)-[r:RELATES_TO {relationship: $rel}]->(b)
                    SET r.citation = $cit, r.effective_date = $eff, r.weight = $w
                    """,
                    src=e["source"],
                    tgt=e["target"],
                    rel=e.get("relationship", "REFERENCES"),
                    cit=e.get("citation", ""),
                    eff=e.get("effective_date", "2024-04-01"),
                    w=float(e.get("weight", 1.0))
                )

        return {"synced": True, "nodes_synced": len(nodes), "edges_synced": len(edges)}

    def execute_cypher(self, query: str) -> Dict[str, Any]:
        if not self.connected or not self.driver:
            return {"connected": False, "message": self.status_message}

        with self.driver.session() as session:
            result = session.run(query)
            records = [dict(r) for r in result]
            return {"connected": True, "engine": "Neo4j External", "row_count": len(records), "rows": records[:100]}

    def get_status(self) -> Dict[str, Any]:
        return {
            "external_neo4j_connected": self.connected,
            "uri_configured": bool(self.uri),
            "status_message": self.status_message
        }
