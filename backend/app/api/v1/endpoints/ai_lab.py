"""
AI Research Lab, Self-RAG, Legal Graph, and Model Training Endpoints.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from app.api.v1.endpoints.auth import get_current_user
from app.models.user import User
from app.services.ai_engine.self_rag import SelfRAGReflector
from app.services.ai_engine.legal_graph import TaxKnowledgeGraph
from app.services.ai_engine.irac_reasoning import IRACDecomposer
from app.services.ai_engine.trainer import run_training_job
from app.services.legal.repository import VERIFIED_PROVISIONS

router = APIRouter()
tax_graph = TaxKnowledgeGraph()

class TrainRequest(BaseModel):
    epochs: Optional[int] = 25
    learning_rate: Optional[float] = 0.01

class SelfRAGRequest(BaseModel):
    query: str
    primary_section: Optional[str] = "115BAC"
    act_code: Optional[str] = "ITA_1961"

@router.post("/train")
def train_tax_model(
    req: TrainRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Triggers an on-demand domain adaptation & fine-tuning run on the current Indian Tax Corpus.
    """
    result = run_training_job(epochs=req.epochs, lr=req.learning_rate)
    return result

@router.post("/self-rag-inspect")
def inspect_self_rag_pipeline(
    req: SelfRAGRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Executes Self-RAG critique tokens [Retrieve], [IsREL], [IsSUP], [IsUSE],
    along with formal IRAC legal decomposition and multi-hop knowledge graph traversal.
    """
    q = req.query.strip()
    
    # 1. Self-RAG Retrieval Need Critique
    retrieval_need = SelfRAGReflector.evaluate_retrieval_need(q)
    
    # 2. Passage Relevance Critique [IsREL]
    critiqued_passages = SelfRAGReflector.critique_passage_relevance(q, VERIFIED_PROVISIONS[:5])
    
    # 3. Grounding Support Critique [IsSUP]
    grounding_support = SelfRAGReflector.critique_grounding_support(q, VERIFIED_PROVISIONS[:3])
    
    # 4. Utility Scoring [IsUSE]
    utility_critique = SelfRAGReflector.critique_utility(q)
    
    # 5. Formal IRAC Legal Decomposition
    irac = IRACDecomposer.decompose(q, req.primary_section or "115BAC", req.act_code or "ITA_1961")
    
    # 6. Multi-Hop Legal Knowledge Graph Subgraph
    graph_subgraph = tax_graph.query_subgraph([req.primary_section or "115BAC", q])
    
    return {
        "query": q,
        "self_rag_reflection_tokens": {
            "retrieve_token": retrieval_need["token"],
            "retrieve_reason": retrieval_need["reason"],
            "support_token": grounding_support["token"],
            "support_status": grounding_support["status"],
            "support_score": grounding_support["support_score"],
            "utility_token": utility_critique["token"],
            "utility_score": utility_critique["score"],
            "is_actionable": utility_critique["is_actionable"],
            "critiqued_passages": critiqued_passages
        },
        "irac_decomposition": irac,
        "knowledge_graph": graph_subgraph
    }

@router.get("/graph")
def get_tax_knowledge_graph(
    term: Optional[str] = Query(None, description="Section or keyword to center graph on")
):
    """
    Returns the complete or filtered Indian Tax Knowledge Graph (GraphRAG).
    """
    terms = [term] if term else ["115BAC", "112A", "269SS", "16_CGST", "43B_H"]
    return tax_graph.query_subgraph(terms)
