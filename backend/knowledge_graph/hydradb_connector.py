"""
TaxOS HydraDB Connector (`hydradb-sdk`)
Integrates HydraDB's managed hybrid retrieval (vector + full-text + knowledge graph + temporal reasoning)
into TaxOS. Configure via environment variables:
  HYDRADB_API_KEY=<your_hydradb_token>
  HYDRADB_DATABASE=taxos_india_tax  (optional)
"""

import json
import os
from typing import Any, Dict, List, Optional


class HydraDBConnector:
    """Connects TaxOS Statutory Knowledge Graph & CA client documents to HydraDB."""

    def __init__(self):
        self.api_key = os.environ.get("HYDRADB_API_KEY", "").strip()
        self.database = os.environ.get("HYDRADB_DATABASE", "taxos_india_tax").strip()
        self.client = None
        self.connected = False
        self.sdk_available = False
        self.status_message = (
            "HydraDB SDK installed. Set HYDRADB_API_KEY in environment/.env to enable live cloud Graph+Vector sync."
        )

        try:
            from hydra_db import HydraDB
            self.sdk_available = True
            if self.api_key:
                self.client = HydraDB(token=self.api_key)
                self.connected = True
                self.status_message = f"HydraDB client initialized for database '{self.database}'."
        except Exception as e:
            self.connected = False
            self.status_message = f"HydraDB initialization error: {e}"

    def build_graph_payload(
        self,
        nodes: Dict[str, Dict[str, Any]],
        edges: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Serializes TaxOS statutory nodes and edges into HydraDB IngestionGraphPayload JSON."""
        entities = [
            {
                "name": n["title"],
                "type": n["type"],
                "description": f"[{nid}] (Effective: {n['effective_from']} | {n['authority']}) {n.get('description', '')}".strip()
            }
            for nid, n in nodes.items()
        ]
        relations = []
        for e in edges:
            src_node = nodes.get(e["source"])
            tgt_node = nodes.get(e["target"])
            if src_node and tgt_node:
                relations.append({
                    "source": src_node["title"],
                    "target": tgt_node["title"],
                    "relation": e["relationship"],
                    "description": f"Effective {e.get('effective_date', '')}: {e.get('citation', '')}".strip()
                })
        return {"entities": entities, "relations": relations}

    def ensure_database(self) -> Dict[str, Any]:
        if not self.connected or not self.client:
            return {"ready": False, "message": self.status_message}
        try:
            status = self.client.databases.status(database=self.database)
            return {"ready": True, "database": self.database, "status": str(status.data)}
        except Exception:
            try:
                created = self.client.databases.create(database=self.database, type="unified")
                return {"ready": True, "database": self.database, "created": True, "response": str(created.data)}
            except Exception as e:
                return {"ready": False, "error": str(e)}

    def sync_knowledge_graph(
        self,
        nodes: Dict[str, Dict[str, Any]],
        edges: List[Dict[str, Any]],
        collection: str = "indian_tax_statutes"
    ) -> Dict[str, Any]:
        """Pushes the TaxOS Statutory Knowledge Graph (entities + relations + text) into HydraDB."""
        if not self.connected or not self.client:
            return {"synced": False, "message": self.status_message}

        self.ensure_database()
        graph_payload = self.build_graph_payload(nodes, edges)
        statutory_summary = "\n".join(
            f"- {n['title']} (Effective {n['effective_from']}, {n['authority']}): {n.get('description', '')}"
            for n in nodes.values()
        )

        resp = self.client.context.ingest(
            database=self.database,
            collection=collection,
            type="knowledge",
            context=statutory_summary,
            graph_payload=json.dumps(graph_payload),
            document_metadata=json.dumps({"source": "TaxOS_Statutory_Graph", "jurisdiction": "India"}),
            upsert="true"
        )
        return {
            "synced": True,
            "database": self.database,
            "collection": collection,
            "entities_pushed": len(graph_payload["entities"]),
            "relations_pushed": len(graph_payload["relations"]),
            "response": str(resp.data)
        }

    def ingest_client_document(
        self,
        client_id: str,
        filename: str,
        file_bytes: bytes
    ) -> Dict[str, Any]:
        """Uploads a client's real file (PDF/CSV/TXT) into a client-isolated HydraDB collection."""
        if not self.connected or not self.client:
            return {"ingested": False, "message": self.status_message}

        self.ensure_database()
        collection = f"client_{client_id.lower()}"
        resp = self.client.context.ingest(
            database=self.database,
            collection=collection,
            type="knowledge",
            documents=[(filename, file_bytes)],
            sub_tenant_id=client_id
        )
        return {
            "ingested": True,
            "database": self.database,
            "collection": collection,
            "filename": filename,
            "response": str(resp.data)
        }

    def query(
        self,
        query: str,
        collection: Optional[str] = None,
        max_results: int = 5
    ) -> Dict[str, Any]:
        """Runs HydraDB hybrid query with graph_context=True and temporal_reasoning=True."""
        if not self.connected or not self.client:
            return {"queried": False, "message": self.status_message, "chunks": []}

        kwargs: Dict[str, Any] = {
            "query": query,
            "database": self.database,
            "type": "knowledge",
            "graph_context": True,
            "temporal_reasoning": True,
            "max_results": max_results
        }
        if collection:
            kwargs["collection"] = collection

        res = self.client.query(**kwargs)
        chunks_out = []
        raw_chunks = getattr(res.data, "chunks", None) or []
        for ch in raw_chunks:
            chunks_out.append({
                "source_title": getattr(ch, "source_title", ""),
                "content": getattr(ch, "chunk_content", str(ch)),
                "score": getattr(ch, "score", None)
            })

        return {
            "queried": True,
            "database": self.database,
            "chunk_count": len(chunks_out),
            "chunks": chunks_out
        }

    def get_status(self) -> Dict[str, Any]:
        return {
            "sdk_installed": self.sdk_available,
            "api_key_configured": bool(self.api_key),
            "connected": self.connected,
            "database": self.database,
            "status_message": self.status_message
        }
