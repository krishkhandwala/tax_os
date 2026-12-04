"""
TaxOS GraphRAG & AI Knowledge Graph API Endpoints (v2)
Backed by KùzuDB (OpenCypher), NetworkX (HippoRAG PPR + Louvain Communities),
Optional External Neo4j AuraDB, and Pure Trained Neural Qwen2.5+PEFT Inference.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import math
import networkx as nx
from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG
from backend.knowledge_graph.graph import TemporalKnowledgeGraph
from backend.inference.runtime import TaxOSInferenceRuntime

router = APIRouter()

# Single shared instances so KùzuDB lock and loaded Neural LLM weights are shared cleanly
kg = TemporalKnowledgeGraph(enable_kuzu=True)
neural_runtime = TaxOSInferenceRuntime(kg=kg)
graph_rag_engine = GraphAugmentedSelfRAG(graph=kg, runtime=neural_runtime)


class GraphQueryDTO(BaseModel):
    query: str = Field(..., description="Legal tax query to trace through Knowledge Graph & Neural Self-RAG")
    financial_year: str = Field(default="2024-25")
    use_neural_model: bool = Field(default=False, description="Set True to run live Qwen2.5+PEFT autoregressive generation")


class CypherQueryDTO(BaseModel):
    cypher: str = Field(
        default="MATCH (a:Provision)-[r:RELATES_TO]->(b:Provision) RETURN a.node_id, r.relationship, b.title LIMIT 15",
        description="Read-only OpenCypher query executed directly against KùzuDB"
    )


class AddGraphNodeDTO(BaseModel):
    node_id: str
    node_type: str = "CIRCULAR"
    title: str
    effective_from: str = "2024-04-01"
    description: str
    authority: str = "CBDT / CBIC"
    precedence_rank: int = 4
    connect_to_id: Optional[str] = None
    relationship: str = "AMENDED_BY"
    citation: str = ""


TYPE_COLOR_MAP = {
    "ACT": {"color": "#1C1E5D", "radius": 24},
    "FINANCE_ACT": {"color": "#2E2D8E", "radius": 22},
    "SECTION": {"color": "#7C3AED", "radius": 19},
    "SUBSECTION": {"color": "#0284C7", "radius": 16},
    "CLAUSE": {"color": "#0D9488", "radius": 16},
    "RULE": {"color": "#059669", "radius": 16},
    "JUDGMENT": {"color": "#D97706", "radius": 24},
    "CIRCULAR": {"color": "#DC2626", "radius": 17}
}


@router.post("/analyze")
def analyze_with_graph_self_rag(dto: GraphQueryDTO):
    """
    Executes HippoRAG Personalized PageRank + KùzuDB OpenCypher + Neural Self-RAG analysis.
    Zero predefined statutory if/elif rules.
    """
    return graph_rag_engine.analyze(
        dto.query,
        financial_year=dto.financial_year,
        use_neural_model=dto.use_neural_model
    )


@router.post("/cypher")
def run_live_opencypher(dto: CypherQueryDTO):
    """Executes a live read-only OpenCypher query directly on the embedded KùzuDB Graph Database."""
    if not kg.kuzu_store:
        raise HTTPException(status_code=503, detail="KùzuDB store is not initialized.")
    try:
        return kg.kuzu_store.execute_cypher(dto.cypher)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Cypher execution error: {e}")


@router.get("/diagnostics")
def get_graph_engine_diagnostics():
    """Returns live diagnostics for KùzuDB, NetworkX algorithms, Louvain communities, Neo4j, and Neural Runtime."""
    return {
        "graph_engine": kg.get_engine_diagnostics(),
        "neural_runtime": neural_runtime.get_runtime_status()
    }


@router.get("/communities")
def get_louvain_communities():
    """Returns Microsoft GraphRAG-style Louvain legal communities discovered by NetworkX."""
    return {
        "algorithm": "NetworkX Louvain Community Detection",
        "community_count": len(kg.communities),
        "communities": list(kg.communities.values())
    }


@router.post("/nodes")
def add_statutory_node(dto: AddGraphNodeDTO):
    """Dynamically adds a new statutory node & edge and persists live into KùzuDB (+ Neo4j if configured)."""
    node = kg.add_dynamic_node_and_persist(
        node_id=dto.node_id,
        node_type=dto.node_type,
        title=dto.title,
        effective_from=dto.effective_from,
        description=dto.description,
        authority=dto.authority,
        precedence_rank=dto.precedence_rank,
        connect_to_id=dto.connect_to_id,
        relationship=dto.relationship,
        citation=dto.citation
    )
    return {"status": "PERSISTED_TO_KUZUDB", "node": node, "total_nodes": len(kg.nodes), "total_edges": len(kg.edges)}


@router.get("/graph-nodes")
def get_knowledge_graph_nodes(financial_year: str = "2024-25"):
    """
    Returns all active statutory nodes computed with NetworkX spring force-directed layout,
    PageRank authority, Betweenness Centrality, and Louvain community cluster IDs.
    """
    # Compute clean force-directed spring layout via NetworkX (deterministic seed)
    undirected = kg.nx_graph.to_undirected()
    pos = nx.spring_layout(undirected, k=0.75, iterations=80, seed=42)

    formatted_nodes = []
    for n_id, n in kg.nodes.items():
        if not kg._is_temporally_valid(n, financial_year):
            continue
        cfg = TYPE_COLOR_MAP.get(n["type"], {"color": "#64748B", "radius": 17})
        px, py = pos.get(n_id, (0.0, 0.0))
        # Map [-1, 1] spring coordinates into SVG viewBox [70..850, 60..540]
        svg_x = int(460 + px * 380)
        svg_y = int(300 + py * 230)

        in_deg = kg.nx_graph.in_degree(n_id)
        out_deg = kg.nx_graph.out_degree(n_id)

        formatted_nodes.append({
            "id": n_id,
            "type": n["type"],
            "title": n["title"],
            "authority": n["authority"],
            "precedence_rank": n["precedence_rank"],
            "effective_from": n["effective_from"],
            "description": n["description"],
            "community_id": n.get("community_id", 0),
            "pagerank": n.get("pagerank", 0.0),
            "betweenness": n.get("betweenness", 0.0),
            "degree": in_deg + out_deg,
            "in_degree": in_deg,
            "out_degree": out_deg,
            "x": svg_x,
            "y": svg_y,
            "color": cfg["color"],
            "radius": cfg["radius"]
        })

    valid_id_set = {n["id"] for n in formatted_nodes}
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
        if e["source"] in valid_id_set and e["target"] in valid_id_set
    ]

    return {
        "financial_year": financial_year,
        "engine": "KuzuDB OpenCypher + NetworkX Spring Layout & Louvain Communities",
        "node_count": len(formatted_nodes),
        "edge_count": len(edges),
        "community_count": len(kg.communities),
        "nodes": formatted_nodes,
        "edges": edges,
        "communities": list(kg.communities.values()),
        "available_types": list(TYPE_COLOR_MAP.keys())
    }


@router.get("/subgraph-search")
def search_subgraph(query: str = Query(..., description="Query to illuminate via HippoRAG Personalized PageRank")):
    """
    Runs HippoRAG Personalized PageRank on NetworkX + KùzuDB OpenCypher to illuminate
    the exact activated multi-hop subgraph for any natural-language tax question.
    """
    ppr = kg.hipporag_ppr_retrieve(query, financial_year="2024-25", top_k=6)
    active_node_ids = [n["node_id"] for n in ppr.get("ranked_nodes", [])]
    active_set = set(active_node_ids)

    active_edge_ids = [
        f"EDGE_{e['source']}_{e['target']}_{idx}"
        for idx, e in enumerate(kg.edges)
        if e["source"] in active_set and e["target"] in active_set
    ]

    reasoning_path = (
        ppr["reasoning_paths"][0]["path_nodes"]
        if ppr.get("reasoning_paths")
        else [n["title"] for n in ppr.get("ranked_nodes", [])[:4]]
    )

    return {
        "query": query,
        "algorithm": "HippoRAG Personalized PageRank + KuzuDB OpenCypher",
        "active_nodes": active_node_ids,
        "active_edges": active_edge_ids,
        "ranked_ppr_nodes": ppr.get("ranked_nodes", []),
        "communities_activated": ppr.get("communities_hit", []),
        "cypher_trace": ppr.get("cypher_trace"),
        "reasoning_path": reasoning_path
    }


@router.get("/hydradb/status")
def get_hydradb_status():
    """Returns HydraDB SDK & connection status."""
    return kg.hydradb_connector.get_status()


@router.post("/hydradb/sync")
def sync_graph_to_hydradb():
    """Syncs the 58-node TaxOS Statutory Knowledge Graph & relationships into HydraDB."""
    return kg.hydradb_connector.sync_knowledge_graph(kg.nodes, kg.edges)


@router.post("/hydradb/query")
def query_hydradb(dto: GraphQueryDTO):
    """Queries HydraDB with graph_context=True and temporal_reasoning=True."""
    return kg.hydradb_connector.query(dto.query)
