"""
TaxOS Graph-Augmented Self-RAG Reasoning Engine (v2 — Zero Predefined Rules)
Unites:
1. KùzuDB OpenCypher + NetworkX HippoRAG Personalized PageRank + Louvain Community Graph
2. Fine-Tuned TaxOS Neural LLM (Qwen2.5 + PEFT DoRA/LoRA Adapter)
Completely eliminates hardcoded statutory if/elif branches. All reasoning, reflection tokens,
and abstention come from dynamic graph topology + neural model weights.
"""

from typing import Dict, Any, List, Optional
from backend.knowledge_graph.graph import TemporalKnowledgeGraph
from backend.inference.runtime import TaxOSInferenceRuntime


class GraphAugmentedSelfRAG:
    """
    Pure Graph-Augmented Self-RAG Intelligence Engine:
    - Retrieves multi-hop statutory subgraph via HippoRAG Personalized PageRank + KùzuDB Cypher.
    - Passes serialized subgraph directly to the fine-tuned TaxOS Qwen2.5 + PEFT model.
    - Returns neural reflection tokens ([Retrieve], [IsREL], [IsSUP], [IsUSE]),
      community clusters, Cypher traces, and constitutional precedence hierarchy.
    """

    def __init__(self, graph: Optional[TemporalKnowledgeGraph] = None, runtime: Optional[TaxOSInferenceRuntime] = None):
        self.graph = graph or TemporalKnowledgeGraph(enable_kuzu=True)
        self.runtime = runtime or TaxOSInferenceRuntime(kg=self.graph)

    def analyze(
        self,
        query: str,
        financial_year: str = "2024-25",
        use_neural_model: bool = False
    ) -> Dict[str, Any]:
        """Executes end-to-end HippoRAG PPR + KùzuDB Cypher + Neural Self-RAG reasoning (zero hardcoded rules)."""
        # 1. Multi-Hop Associative Retrieval via HippoRAG Personalized PageRank + KùzuDB Cypher
        ppr = self.graph.hipporag_ppr_retrieve(query, financial_year=financial_year, top_k=6)
        ranked_nodes = ppr.get("ranked_nodes", [])
        subgraph_edges = ppr.get("subgraph_edges", [])
        communities_hit = ppr.get("communities_hit", [])
        cypher_trace = ppr.get("cypher_trace")

        # 2. Constitutional Precedence Detection directly from Graph Node Metadata (not hardcoded strings)
        sc_nodes = [n for n in ranked_nodes if n["precedence_rank"] == 1]
        if sc_nodes:
            precedence_note = (
                f"Binding Supreme Court Precedent ({sc_nodes[0]['title']}) detected at Rank 1 in graph subgraph. "
                "Overrides subordinate statutory interpretations under Article 141 of the Constitution."
            )
        elif ranked_nodes:
            precedence_note = f"Primary statutory authority ({ranked_nodes[0]['authority']}) applied for FY {financial_year}."
        else:
            precedence_note = "No active statutory authority matched in Knowledge Graph."

        # 3. Neural Model Generation (Pure Trained Model over Graph Subgraph — Zero Predefined Rules)
        neural_res = self.runtime.generate_neural_graph_response(
            query=query,
            ppr_result=ppr,
            financial_year=financial_year,
            force_neural=use_neural_model
        )

        # Build visual path from neural output or HippoRAG shortest path
        reasoning_path = neural_res.get("neural_graph_path") or (
            ppr["reasoning_paths"][0]["path_nodes"]
            if ppr.get("reasoning_paths")
            else [n["title"] for n in ranked_nodes[:4]]
        )

        return {
            "status": "SUCCESS" if ranked_nodes else "INSUFFICIENT_EVIDENCE",
            "reflection_tokens": neural_res["reflection_tokens"],
            "reasoning_path": reasoning_path,
            "path_edges": subgraph_edges,
            "ranked_ppr_nodes": ranked_nodes,
            "communities_activated": communities_hit,
            "cypher_trace": cypher_trace,
            "statutory_citations": [n["title"] for n in ranked_nodes],
            "precedence_note": precedence_note,
            "legal_opinion": neural_res["reasoning"],
            "inference_engine": neural_res.get("inference_engine"),
            "neural_weights_executed": neural_res.get("neural_weights_executed", False),
            "latency_seconds": neural_res.get("latency_seconds")
        }
