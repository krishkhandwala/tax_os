"""
Automated Tests for TaxOS Advanced Graph DB (KùzuDB + NetworkX HippoRAG + Louvain)
and Zero-Rule Graph-Augmented Self-RAG Engine.
"""

from backend.knowledge_graph.graph import TemporalKnowledgeGraph
from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG
from backend.dataset.validator import DatasetValidator


def test_kuzudb_and_opencypher_queries():
    kg = TemporalKnowledgeGraph(enable_kuzu=True)
    diag = kg.get_engine_diagnostics()
    assert diag["total_nodes"] >= 50
    assert diag["total_edges"] >= 50
    assert diag["total_communities"] >= 5
    assert diag["kuzu_db"]["cypher_supported"] is True

    res = kg.kuzu_store.execute_cypher(
        "MATCH (a:Provision)-[r:RELATES_TO]->(b:Provision) WHERE b.node_type = 'JUDGMENT' RETURN a.node_id, b.title LIMIT 5"
    )
    assert res["row_count"] >= 3


def test_hipporag_personalized_pagerank_safari_retreats():
    kg = TemporalKnowledgeGraph(enable_kuzu=False)
    ppr = kg.hipporag_ppr_retrieve("shopping mall construction ITC GST 17(5)", financial_year="2024-25")
    top_ids = [n["node_id"] for n in ppr["ranked_nodes"][:3]]
    assert "JUDGMENT_SAFARI_RETREATS" in top_ids or "SEC_17_5" in top_ids


def test_temporal_filtering_excludes_future_law():
    kg = TemporalKnowledgeGraph(enable_kuzu=False)
    # Section 43B(h) took effect 2024-04-01; querying FY 2022-23 must NOT return SEC_43B_H
    ppr_old = kg.hipporag_ppr_retrieve("Section 43B(h) MSME payment delay", financial_year="2022-23")
    old_ids = [n["node_id"] for n in ppr_old["ranked_nodes"]]
    assert "SEC_43B_H" not in old_ids

    ppr_new = kg.hipporag_ppr_retrieve("Section 43B(h) MSME payment delay", financial_year="2024-25")
    new_ids = [n["node_id"] for n in ppr_new["ranked_nodes"]]
    assert "SEC_43B_H" in new_ids


def test_zero_rule_graph_self_rag_and_abstention():
    engine = GraphAugmentedSelfRAG()
    # Grounded Supreme Court query
    res = engine.analyze("Employee PF contribution deposited late after due date Checkmate Services")
    assert res["status"] == "SUCCESS"
    assert res["reflection_tokens"]["is_sup"] == "[IsSUP: FULLY_SUPPORTED]"
    assert "Supreme Court" in res["precedence_note"]

    # Out-of-scope abstention query
    abstain = engine.analyze("Norwegian offshore maritime oil tax rate in 2030")
    assert abstain["status"] == "INSUFFICIENT_EVIDENCE"
    assert abstain["reflection_tokens"]["is_sup"] == "[IsSUP: INSUFFICIENT_EVIDENCE]"


def test_144_record_graph_selfrag_dataset_valid():
    v = DatasetValidator()
    tr = v.validate_jsonl_file("backend/dataset/train.jsonl")
    va = v.validate_jsonl_file("backend/dataset/val.jsonl")
    te = v.validate_jsonl_file("backend/dataset/test.jsonl")
    assert tr["is_clean"] is True and tr["valid_records"] >= 100
    assert va["is_clean"] is True and va["valid_records"] >= 10
    assert te["is_clean"] is True and te["valid_records"] >= 10


def test_hydradb_connector_and_graph_payload():
    kg = TemporalKnowledgeGraph(enable_kuzu=False)
    status = kg.hydradb_connector.get_status()
    assert status["sdk_installed"] is True
    assert status["database"] == "taxos_india_tax"

    payload = kg.hydradb_connector.build_graph_payload(kg.nodes, kg.edges)
    assert len(payload["entities"]) == len(kg.nodes)
    assert len(payload["relations"]) == len(kg.edges)
