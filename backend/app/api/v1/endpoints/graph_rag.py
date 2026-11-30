"""
TaxOS GraphRAG & Self-RAG API Endpoints
Provides real-time multi-hop graph path exploration and Self-RAG reflection analysis.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG
from backend.knowledge_graph.graph import TemporalKnowledgeGraph

router = APIRouter()
graph_rag_engine = GraphAugmentedSelfRAG()
kg = TemporalKnowledgeGraph()


class GraphQueryDTO(BaseModel):
    query: str = Field(..., description="Legal tax query to trace through Knowledge Graph & Self-RAG")
    financial_year: str = Field(default="2024-25")


@router.post("/analyze")
def analyze_with_graph_self_rag(dto: GraphQueryDTO):
    """
    Executes full multi-hop statutory graph traversal,
    computes Self-RAG reflection tokens, and returns deterministic execution instructions.
    """
    return graph_rag_engine.analyze(dto.query, financial_year=dto.financial_year)


@router.get("/graph-nodes")
def get_knowledge_graph_nodes(financial_year: str = "2024-25"):
    """Returns statutory nodes and edges active for the given financial year."""
    active_nodes = [
        {
            "id": n["node_id"],
            "type": n["type"],
            "title": n["title"],
            "authority": n["authority"],
            "precedence_rank": n["precedence_rank"],
            "description": n["description"]
        }
        for n in kg.nodes.values()
    ]
    edges = [
        {
            "source": e["source"],
            "target": e["target"],
            "relationship": e["relationship"],
            "citation": e["citation"]
        }
        for e in kg.edges
    ]
    return {
        "financial_year": financial_year,
        "node_count": len(active_nodes),
        "edge_count": len(edges),
        "nodes": active_nodes,
        "edges": edges
    }
