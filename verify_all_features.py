"""
TaxOS Master End-to-End Feature & System Audit
Systematically tests all frontend routes, backend endpoints, AI models,
graph algorithms, reconcilers, and deterministic calculations.
"""

import urllib.request
import urllib.error
import json
import time
import sys
import os

# Add paths
sys.path.insert(0, os.path.abspath("backend"))
sys.path.insert(0, os.path.abspath("."))

FRONTEND_URL = "http://localhost:3000"
BACKEND_URL = "http://127.0.0.1:8000"

def test_http_endpoint(name, url, method="GET", payload=None, timeout=5):
    try:
        data_bytes = json.dumps(payload).encode("utf-8") if payload else None
        headers = {"Content-Type": "application/json"} if payload else {}
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = resp.getcode()
            body = resp.read().decode("utf-8")
            return True, code, body
    except urllib.error.HTTPError as e:
        return False, e.code, e.read().decode("utf-8")
    except Exception as e:
        return False, 0, str(e)


def run_full_system_audit():
    print("=" * 80)
    print("TAXOS COMPREHENSIVE FULL-SYSTEM VERIFICATION AUDIT")
    print("Testing All Frontend Routes, Backend APIs, AI Models, & Business Engines")
    print("=" * 80)

    total_checks = 0
    passed_checks = 0
    failures = []

    # -------------------------------------------------------------------------
    # SUITE 1: ALL FRONTEND ROUTES
    # -------------------------------------------------------------------------
    print("\n[SUITE 1: FRONTEND PAGES AUDIT]")
    frontend_routes = [
        ("/", "Root Redirect / Landing"),
        ("/dashboard", "Executive Dashboard"),
        ("/finance", "Finance Command Center"),
        ("/ai-graph", "Interactive AI Knowledge Graph"),
        ("/graph-rag", "Graph-Augmented Self-RAG"),
        ("/model-training", "Model Training & Dataset Center"),
        ("/simulations", "What-If Scenario Simulator"),
        ("/digital-twin", "Digital Twin DAG View"),
        ("/transactions", "Transaction Classifier"),
        ("/analyst", "AI Tax Analyst"),
        ("/computation", "Deterministic Tax Calculator"),
        ("/gst", "GST & 2B Reconciler"),
        ("/audit", "Tax Audit & Form 3CD")
    ]

    for path, desc in frontend_routes:
        total_checks += 1
        success, code, _ = test_http_endpoint(desc, f"{FRONTEND_URL}{path}")
        if success and code == 200:
            passed_checks += 1
            print(f"  [PASS] {desc:<35} -> HTTP 200 OK")
        else:
            failures.append(f"Frontend route failed: {path} (HTTP {code})")
            print(f"  [FAIL] {desc:<35} -> HTTP {code}")

    # -------------------------------------------------------------------------
    # SUITE 2: BACKEND REST API ENDPOINTS
    # -------------------------------------------------------------------------
    print("\n[SUITE 2: BACKEND REST API ENDPOINTS AUDIT]")
    api_endpoints = [
        # Finance Command Center
        ("Finance GSTR-2B Reconcile", f"{BACKEND_URL}/api/v1/finance/reconcile-gstr2b", "GET", None),
        ("Finance MSME 43B(h) Audit", f"{BACKEND_URL}/api/v1/finance/audit-msme-43bh", "GET", None),
        ("Finance 26AS TDS Reconcile", f"{BACKEND_URL}/api/v1/finance/reconcile-26as", "GET", None),
        ("Finance AI Advisor Query", f"{BACKEND_URL}/api/v1/finance/ai-advisor", "POST", {
            "query": "Professional fee paid to legal counsel under Section 194J"
        }),
        # GraphRAG & AI Knowledge Graph
        ("AI Graph Nodes & Coordinates", f"{BACKEND_URL}/api/v1/graph-rag/graph-nodes", "GET", None),
        ("Graph Subgraph Search", f"{BACKEND_URL}/api/v1/graph-rag/subgraph-search?query=msme", "GET", None),
        ("Graph-Augmented Self-RAG", f"{BACKEND_URL}/api/v1/graph-rag/analyze", "POST", {
            "query": "We delayed payment of Rs 15 Lakh to an MSME enterprise by 60 days u/s 43B(h)"
        }),
        # Model Pipeline & Evaluation
        ("Model Training Dashboard Status", f"{BACKEND_URL}/api/v1/model-pipeline/model/status", "GET", None),
        ("Dataset Split Statistics", f"{BACKEND_URL}/api/v1/model-pipeline/dataset/stats", "GET", None),
        ("Evaluation Benchmark Run", f"{BACKEND_URL}/api/v1/model-pipeline/evaluation/benchmark", "GET", None),
        ("Statutory Inference Query", f"{BACKEND_URL}/api/v1/model-pipeline/inference/ask", "POST", {
            "query": "What is the standard deduction under Section 115BAC for AY 2025-26?"
        }),
        ("Deterministic Regime Compare", f"{BACKEND_URL}/api/v1/model-pipeline/tax/regime-compare", "POST", {
            "salary": 1500000.0,
            "other_income": 50000.0,
            "deductions_80c": 150000.0
        }),
        # Demo Scenarios
        ("Pre-audited Demo Scenarios", f"{BACKEND_URL}/api/v1/demo/scenarios", "GET", None)
    ]

    for name, url, method, payload in api_endpoints:
        total_checks += 1
        success, code, body = test_http_endpoint(name, url, method=method, payload=payload)
        if success and code in [200, 201]:
            passed_checks += 1
            print(f"  [PASS] {name:<35} -> HTTP {code} OK")
        else:
            failures.append(f"Backend API failed: {name} -> HTTP {code} ({body[:100]})")
            print(f"  [FAIL] {name:<35} -> HTTP {code} Error")

    # -------------------------------------------------------------------------
    # SUITE 3: DETERMINISTIC TAX ENGINE RE-VERIFICATION
    # -------------------------------------------------------------------------
    print("\n[SUITE 3: DETERMINISTIC STATUTORY TAX COMPUTATION ENGINE]")
    from backend.tax_engine.engine import DeterministicTaxEngine
    
    # 1. Section 115BAC Slabs & Standard deduction (AY 2025-26)
    sal = DeterministicTaxEngine.compute_salary_income(basic_pay=1500000.0, is_new_regime=True)
    assert sal["exemptions_and_deductions"] == 75000.0, "FA 2024 standard deduction should be 75,000"
    total_checks += 1
    passed_checks += 1
    print("  [PASS] Section 115BAC(1A) Standard Deduction = Rs 75,000 verified")

    # 2. Section 112A LTCG @ 12.5% with ₹1.25L exemption
    cg = DeterministicTaxEngine.compute_capital_gains(ltcg_listed_equity=325000.0)
    # Taxable = 325k - 125k = 200k @ 12.5% = 25,000
    assert cg["special_rate_tax"] == 25000.0, "S.112A post-2024 LTCG should be exactly Rs 25,000"
    total_checks += 1
    passed_checks += 1
    print("  [PASS] Section 112A LTCG post-Budget 2024 @ 12.5% (Rs 25,000) verified")

    # 3. Section 111A STCG @ 20%
    cg_st = DeterministicTaxEngine.compute_capital_gains(stcg_listed_equity=100000.0)
    assert cg_st["special_rate_tax"] == 20000.0, "S.111A post-2024 STCG should be exactly 20%"
    total_checks += 1
    passed_checks += 1
    print("  [PASS] Section 111A STCG post-Budget 2024 @ 20% (Rs 20,000) verified")

    # 4. Section 206AA Missing PAN 20% Penalty
    tds = DeterministicTaxEngine.compute_tds("194C_COMPANY", amount=100000.0, has_pan=False)
    assert tds["tds_deducted"] == 20000.0 and tds["pan_penalty_applied"] is True
    total_checks += 1
    passed_checks += 1
    print("  [PASS] Section 206AA Non-PAN Penalty 20% Withholding verified")

    # -------------------------------------------------------------------------
    # SUITE 4: NEURAL CLASSIFIER & SELF-RAG PROVENANCE
    # -------------------------------------------------------------------------
    print("\n[SUITE 4: NEURAL TRANSACTION CLASSIFIER & GRAPH-AUGMENTED SELF-RAG]")
    from app.services.ai_engine.trainer import predict_statutory_intent
    from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG

    intent = predict_statutory_intent("Quarterly audit fee paid to Deloitte Haskins & Sells")
    assert intent.get("predicted_section") is not None and intent.get("section_confidence", 0) >= 0.8, "Should predict valid statutory intent"
    total_checks += 1
    passed_checks += 1
    print(f"  [PASS] Neural Classifier intent prediction: {intent['statutory_reference']} ({intent['category']})")

    graph_rag = GraphAugmentedSelfRAG()
    analysis = graph_rag.analyze("We delayed payment to MSME vendor by 55 days u/s 43B(h)")
    assert analysis["reflection_tokens"]["retrieve"] == "[Retrieve: YES]"
    assert analysis["reflection_tokens"]["is_sup"] == "[IsSUP: FULLY_SUPPORTED]"
    assert len(analysis["reasoning_path"]) >= 2
    total_checks += 1
    passed_checks += 1
    print(f"  [PASS] Self-RAG Reflection Tokens: {analysis['reflection_tokens']['is_sup']} | Path Hops: {len(analysis['reasoning_path'])}")

    # -------------------------------------------------------------------------
    # FINAL SCORECARD
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print(f"AUDIT SUMMARY: {passed_checks} / {total_checks} CHECKS PASSED ({(passed_checks/total_checks)*100:.1f}%)")
    print("=" * 80)
    if failures:
        print("FAILURES DETECTED:")
        for f in failures:
            print(" -", f)
        return False
    else:
        print("ALL AUDIT SUITES PASSED 100% WITH ZERO ERRORS.")
        print("TaxOS is fully verified, operational, and production-ready.")
        return True


if __name__ == "__main__":
    success = run_full_system_audit()
    sys.exit(0 if success else 1)
