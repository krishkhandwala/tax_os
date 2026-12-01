"""
TaxOS Embedded Graph Database Store (KùzuDB)
Provides a real, persistent, disk-backed Property Graph Database with native OpenCypher
query execution (zero background daemon RAM overhead).
"""

import os
import shutil
from typing import Dict, List, Any, Optional
import kuzu


class KuzuGraphStore:
    """
    Persistent embedded Cypher Graph Database powered by KùzuDB.
    Stores Indian statutory nodes (Acts, Sections, Rules, Circulars, Judgments)
    and directed legal relationships with temporal validity.
    """

    def __init__(self, db_path: str = "backend/data/taxos_kuzu_db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        try:
            self.db = kuzu.Database(self.db_path)
            self.mode = "persistent"
        except RuntimeError:
            # If live uvicorn server holds the exclusive disk lock, use in-memory KuzuDB for concurrent test/CLI runs
            self.db = kuzu.Database(":memory:")
            self.mode = "in-memory (concurrent lock fallback)"
        self.conn = kuzu.Connection(self.db)
        self._ensure_schema()

    def _ensure_schema(self):
        """Creates typed node and relationship tables in KùzuDB if not present."""
        try:
            self.conn.execute("""
                CREATE NODE TABLE IF NOT EXISTS Provision(
                    node_id STRING,
                    node_type STRING,
                    title STRING,
                    effective_from STRING,
                    effective_until STRING,
                    authority STRING,
                    precedence_rank INT64,
                    description STRING,
                    community_id INT64,
                    pagerank DOUBLE,
                    PRIMARY KEY (node_id)
                )
            """)
            self.conn.execute("""
                CREATE REL TABLE IF NOT EXISTS RELATES_TO(
                    FROM Provision TO Provision,
                    relationship STRING,
                    effective_date STRING,
                    citation STRING,
                    weight DOUBLE
                )
            """)
        except Exception as e:
            print(f"[KuzuGraphStore] Schema initialization note: {e}")

    def sync_from_graph(self, nodes: Dict[str, Dict[str, Any]], edges: List[Dict[str, Any]]):
        """Synchronizes nodes and edges into KùzuDB cleanly (idempotent MERGE)."""
        for node_id, n in nodes.items():
            self.conn.execute(
                """
                MERGE (p:Provision {node_id: $node_id})
                SET p.node_type = $node_type,
                    p.title = $title,
                    p.effective_from = $effective_from,
                    p.effective_until = $effective_until,
                    p.authority = $authority,
                    p.precedence_rank = $precedence_rank,
                    p.description = $description,
                    p.community_id = $community_id,
                    p.pagerank = $pagerank
                """,
                {
                    "node_id": node_id,
                    "node_type": str(n.get("type", "SECTION")),
                    "title": str(n.get("title", "")),
                    "effective_from": str(n.get("effective_from", "1962-04-01")),
                    "effective_until": str(n.get("effective_until") or "9999-12-31"),
                    "authority": str(n.get("authority", "Parliament of India")),
                    "precedence_rank": int(n.get("precedence_rank", 2)),
                    "description": str(n.get("description", "")),
                    "community_id": int(n.get("community_id", 0)),
                    "pagerank": float(n.get("pagerank", 0.0)),
                }
            )

        # Clear and re-insert edges cleanly to prevent duplicate parallel edges on reload
        try:
            self.conn.execute("MATCH ()-[r:RELATES_TO]->() DELETE r")
        except Exception:
            pass

        for e in edges:
            src = e["source"]
            tgt = e["target"]
            if src in nodes and tgt in nodes:
                self.conn.execute(
                    """
                    MATCH (a:Provision {node_id: $src}), (b:Provision {node_id: $tgt})
                    CREATE (a)-[:RELATES_TO {
                        relationship: $rel,
                        effective_date: $eff,
                        citation: $cit,
                        weight: $w
                    }]->(b)
                    """,
                    {
                        "src": src,
                        "tgt": tgt,
                        "rel": str(e.get("relationship", "REFERENCES")),
                        "eff": str(e.get("effective_date", "2024-04-01")),
                        "cit": str(e.get("citation", "")),
                        "w": float(e.get("weight", 1.0)),
                    }
                )

    def execute_cypher(self, cypher_query: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes a live read-only OpenCypher query against KùzuDB.
        Blocks destructive DDL/DML from untrusted API callers.
        """
        forbidden = ["DROP ", "DELETE ", "DETACH ", "CREATE ", "MERGE ", "SET ", "REMOVE ", "COPY "]
        upper_q = cypher_query.upper()
        if any(kw in upper_q for kw in forbidden):
            raise ValueError("Only read-only OpenCypher queries (MATCH / RETURN) are allowed via this endpoint.")

        result = self.conn.execute(cypher_query, params or {})
        columns = result.get_column_names()
        rows = []
        while result.has_next():
            row = result.get_next()
            rows.append(dict(zip(columns, row)))

        return {
            "engine": "KuzuDB (Embedded OpenCypher)",
            "db_path": self.db_path,
            "columns": columns,
            "row_count": len(rows),
            "rows": rows[:100]
        }

    def query_multihop_cypher(self, seed_id: str, year_end: str, max_hops: int = 3) -> List[Dict[str, Any]]:
        """Executes a real variable-length OpenCypher multi-hop traversal from a seed node."""
        q = f"""
            MATCH (a:Provision {{node_id: $seed}})-[r:RELATES_TO*1..{max_hops}]->(b:Provision)
            WHERE b.effective_from <= $year_end
            RETURN a.node_id AS source_id,
                   b.node_id AS target_id,
                   b.title AS target_title,
                   b.node_type AS target_type,
                   b.precedence_rank AS precedence_rank,
                   b.description AS description
            LIMIT 25
        """
        res = self.conn.execute(q, {"seed": seed_id, "year_end": year_end})
        cols = res.get_column_names()
        out = []
        while res.has_next():
            out.append(dict(zip(cols, res.get_next())))
        return out

    def get_stats(self) -> Dict[str, Any]:
        n_res = self.conn.execute("MATCH (p:Provision) RETURN count(p) AS cnt")
        node_count = n_res.get_next()[0] if n_res.has_next() else 0
        e_res = self.conn.execute("MATCH ()-[r:RELATES_TO]->() RETURN count(r) AS cnt")
        edge_count = e_res.get_next()[0] if e_res.has_next() else 0
        return {
            "engine": "KuzuDB",
            "version": kuzu.__version__,
            "persistent_path": self.db_path,
            "node_count": node_count,
            "edge_count": edge_count,
            "cypher_supported": True
        }
