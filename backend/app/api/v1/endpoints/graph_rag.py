"""
TaxOS GraphRAG & AI Knowledge Graph API Endpoints
Provides real-time multi-hop graph path exploration, visual layout coordinates,
centrality metrics, and Self-RAG reflection analysis.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import math
from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG
from backend.knowledge_graph.graph import TemporalKnowledgeGraph

router = APIRouter()
graph_rag_engine = GraphAugmentedSelfRAG()
kg = TemporalKnowledgeGraph()


class GraphQueryDTO(BaseModel):
    query: str = Field(..., description="Legal tax query to trace through Knowledge Graph & Self-RAG")
    financial_year: str = Field(default="2024-25")


# Deterministic cluster coordinates for graph visualization
TYPE_COORDINATE_MAP = {
    "ACT": {"x_base": 150, "y_base": 120, "color": "#1C1E5D", "radius": 24},
    "FINANCE_ACT": {"x_base": 150, "y_base": 280, "color": "#2E2D8E", "radius": 22},
    "SECTION": {"x_base": 420, "y_base": 200, "color": "#7C3AED", "radius": 20},
    "SUBSECTION": {"x_base": 550, "y_base": 360, "color": "#0284C7", "radius": 16},
    "CLAUSE": {"x_base": 680, "y_base": 240, "color": "#0D9488", "radius": 16},
    "RULE": {"x_base": 400, "y_base": 480, "color": "#059669", "radius": 16},
    "JUDGMENT": {"x_base": 720, "y_base": 120, "color": "#D97706", "radius": 24},
    "CIRCULAR": {"x_base": 780, "y_base": 380, "color": "#DC2626", "radius": 18}
}


@router.post("/analyze")
def analyze_with_graph_self_rag(dto: GraphQueryDTO):
    """
    Executes full multi-hop statutory graph traversal,
    computes Self-RAG reflection tokens, and returns deterministic execution instructions.
    """
    return graph_rag_engine.analyze(dto.query, financial_year=dto.financial_year)


@router.get("/graph-nodes")
def get_knowledge_graph_nodes(financial_year: str = "2024-25"):
    """
    Returns statutory nodes with visual coordinates, degree centrality,
    and active relationship edges for the interactive canvas.
    """
    # Compute in-degree and out-degree
    degree_map = {n: {"in": 0, "out": 0, "total": 0} for n in kg.nodes}
    for e in kg.edges:
        if e["source"] in degree_map:
            degree_map[e["source"]]["out"] += 1
            degree_map[e["source"]]["total"] += 1
        if e["target"] in degree_map:
            degree_map[e["target"]]["in"] += 1
            degree_map[e["target"]]["total"] += 1

    # Position nodes with slight deterministic radial offset per cluster
    type_counts = {}
    formatted_nodes = []

    for n_id, n in kg.nodes.items():
        n_type = n["type"]
        idx = type_counts.get(n_type, 0)
        type_counts[n_type] = idx + 1

        cfg = TYPE_COORDINATE_MAP.get(n_type, {"x_base": 400, "y_base": 300, "color": "#64748B", "radius": 18})
        
        # Staggered positioning
        angle = idx * 1.15
        radius_offset = 35 * (idx + 1)
        x = cfg["x_base"] + int(math.cos(angle) * (radius_offset % 70))
        y = cfg["y_base"] + int(math.sin(angle) * (radius_offset % 70))

        formatted_nodes.append({
            "id": n_id,
            "type": n_type,
            "title": n["title"],
            "authority": n["authority"],
            "precedence_rank": n["precedence_rank"],
            "description": n["description"],
            "degree": degree_map[n_id]["total"],
            "in_degree": degree_map[n_id]["in"],
            "out_degree": degree_map[n_id]["out"],
            "x": x,
            "y": y,
            "color": cfg["color"],
            "radius": cfg["radius"]
        })

    edges = [
        {
            "id": f"EDGE_{e['source']}_{e['target']}_{idx}",
            "source": e["source"],
            "target": e["target"],
            "relationship": e["relationship"],
            "citation": e["citation"],
            "effective_date": e["effective_date"]
        }
        for idx, e in enumerate(kg.edges)
    ]

    return {
        "financial_year": financial_year,
        "node_count": len(formatted_nodes),
        "edge_count": len(edges),
        "nodes": formatted_nodes,
        "edges": edges,
        "available_types": list(TYPE_COORDINATE_MAP.keys())
    }


@router.get("/subgraph-search")
def search_subgraph(query: str = Query(..., description="Query to illuminate matching subgraph")):
    """
    Finds seed nodes matching query tokens and returns the active subgraph
    and active edge connections for visual path illumination.
    """
    analysis = graph_rag_engine.analyze(query)
    active_node_ids = set()
    for hop_title in analysis.get("reasoning_path", []):
        for n_id, node in kg.nodes.items():
            if node["title"] == hop_title:
                active_node_ids.add(n_id)

    # Find active edges connecting these nodes
    active_edge_ids = set()
    for idx, e in enumerate(kg.edges):
        if e["source"] in active_node_ids and e["target"] in active_node_ids:
            active_edge_ids.add(f"EDGE_{e['source']}_{e['target']}_{idx}")

    return {
        "query": query,
        "active_nodes": list(active_node_ids),
        "active_edges": list(active_edge_ids),
        "reasoning_path": analysis.get("reasoning_path", []),
        "reflection_tokens": analysis.get("reflection_tokens", {}),
        "precedence_note": analysis.get("precedence_note", "")
    }
