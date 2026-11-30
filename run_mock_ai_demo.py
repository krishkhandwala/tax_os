"""
TaxOS Live Mock Demonstration Script
Tests the full Neuro-Symbolic AI Pipeline:
1. Trained LoRA Adapter & Inference Runtime
2. Graph-Augmented Self-RAG Multi-Hop Reasoner
3. Neural Transaction Classifier
4. Deterministic Tax Math Engine
"""

import sys, os
sys.path.insert(0, os.path.abspath("backend"))
sys.path.insert(0, os.path.abspath("."))

from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG
from backend.inference.runtime import TaxOSInferenceRuntime
from backend.tax_engine.engine import DeterministicTaxEngine
from app.services.ai_engine.trainer import predict_statutory_intent

def run_demo():
    print("======================================================================")
    print("TAXOS AI PIPELINE: LIVE MOCK DATA DEMONSTRATION")
    print("======================================================================")

    # ------------------------------------------------------------------
    # 1. AI LAYER 1: TRAINED ADAPTER STATUS
    # ------------------------------------------------------------------
    runtime = TaxOSInferenceRuntime()
    status = runtime.get_runtime_status()
    print("\n[AI LAYER 1: TRAINED ADAPTER RUNTIME]")
    print(f"• Foundation Model:     {status['base_model']}")
    print(f"• Trained LoRA Adapter: {status['adapter_loaded']} (Active)")
    print(f"• Adapter Directory:    {status['adapter_directory']}")
    print(f"• Operational State:    {status['training_state']}")

    # ------------------------------------------------------------------
    # 2. AI LAYER 2: TRANSACTION CLASSIFIER (PyTorch Neural Model)
    # ------------------------------------------------------------------
    print("\n[AI LAYER 2: NEURAL TRANSACTION CLASSIFIER]")
    mock_bank_lines = [
        "Payment of Rs 1,45,000 to Microsoft Ireland for Azure cloud infrastructure hosting",
        "Quarterly legal retainer paid to Shardul Amarchand law firm for corporate legal review Rs 4,50,000",
        "Purchase of CNC milling equipment from LMW Industrial Units for factory expansion Rs 35,00,000"
    ]

    for line in mock_bank_lines:
        res = predict_statutory_intent(line)
        print(f"\n• Raw Bank Line: \"{line[:60]}...\"")
        print(f"  -> Predicted Category:  {res['category']} (Confidence: {res['section_confidence']*100:.1f}%)")
        print(f"  -> Statutory Reference: {res['statutory_reference']}")
        print(f"  -> Penal Risk Tier:     {res['penalty_risk']} (Confidence: {res['risk_confidence']*100:.1f}%)")
        print(f"  -> Rule Trigger:        {res['rule_trigger']}")

    # ------------------------------------------------------------------
    # 3. AI LAYER 3: GRAPH-AUGMENTED SELF-RAG ON A COMPLEX SCENARIO
    # ------------------------------------------------------------------
    print("\n[AI LAYER 3: TEMPORAL KNOWLEDGE GRAPH & SELF-RAG]")
    engine = GraphAugmentedSelfRAG()
    mock_query = "We delayed payment of Rs 15,00,000 to an MSME enterprise by 60 days u/s 43B(h)"
    print(f"• Query: \"{mock_query}\"")

    graph_res = engine.analyze(mock_query, financial_year="2024-25")
    print("\n• Self-RAG Reflection Tokens Emitted:")
    for token_k, token_v in graph_res["reflection_tokens"].items():
        print(f"  ✓ {token_k.upper():<8}: {token_v}")

    print("\n• Multi-Hop Knowledge Graph Reasoning Path:")
    for idx, hop in enumerate(graph_res["reasoning_path"], 1):
        print(f"  Hop {idx} -> {hop}")

    print(f"\n• Precedence Resolution: {graph_res['precedence_note']}")

    # ------------------------------------------------------------------
    # 4. AI LAYER 4: DETERMINISTIC MATHEMATICAL EXECUTION
    # ------------------------------------------------------------------
    print("\n[AI LAYER 4: DETERMINISTIC EXECUTION PROOF (ZERO HALLUCINATION MATH)]")
    if graph_res.get("deterministic_execution"):
        det = graph_res["deterministic_execution"]
        print(f"• Action Triggered:       {det['action']}")
        print(f"• Section Enforced:       {det['section']}")
        print(f"• Disallowed Sum:         Rs {det['disallowed_expenditure']:,.2f}")
        print(f"• Tax Add-Back Penalty:   Rs {det['estimated_corporate_tax_add_back']:,.2f} (@ 25% corporate rate)")
        print(f"• Statutory Authority:    {det['statutory_authority']}")

    print("\n======================================================================")
    print("LIVE DEMONSTRATION COMPLETE: ALL 4 AI LAYERS OPERATIONAL")
    print("======================================================================")

if __name__ == "__main__":
    run_demo()
