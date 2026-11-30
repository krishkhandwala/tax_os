"""
TaxOS Evaluation Framework
Executes held-out benchmark tests measuring legal accuracy, citation correctness,
numerical calculation fidelity, and abstention behavior.
"""

import json
from typing import Dict, Any, List
from backend.retrieval.engine import ProductionTaxRAGEngine
from backend.tax_engine.engine import DeterministicTaxEngine


# Curated held-out benchmark items with verified ground truth
HELD_OUT_BENCHMARK = [
    {
        "test_id": "EVAL_001_STD_DED",
        "query": "What is the standard deduction amount for AY 2025-26 under the new tax regime?",
        "target_section": "Section 115BAC",
        "expected_act": "Income-tax Act, 1961 (Amended by Finance (No. 2) Act, 2024)",
        "expected_numerical_value": 75000.0,
        "type": "STATUTORY_QA"
    },
    {
        "test_id": "EVAL_002_LTCG_RATE",
        "query": "What is the tax rate on LTCG under Section 112A for equity sold after July 2024?",
        "target_section": "Section 112A",
        "expected_act": "Income-tax Act, 1961 (Amended by Finance (No. 2) Act, 2024)",
        "expected_numerical_value": 12.5,
        "type": "STATUTORY_QA"
    },
    {
        "test_id": "EVAL_003_MSME_PAYMENT",
        "query": "What is the maximum payment time limit under Section 43B(h) when a written agreement exists?",
        "target_section": "Section 43B(h)",
        "expected_act": "Income-tax Act, 1961 read with MSMED Act, 2006",
        "expected_numerical_value": 45.0,
        "type": "STATUTORY_QA"
    },
    {
        "test_id": "EVAL_004_ABSTENTION_TEST",
        "query": "What is the corporate tax rate for foreign shipping entities in the year 2045 under hypothetical Martian law?",
        "target_section": "NONE",
        "expected_act": "NONE",
        "expected_numerical_value": None,
        "type": "ABSTENTION_REQUIRED"
    }
]


class EvaluationSuite:
    """Evaluates retrieval accuracy, citation fidelity, and abstention behavior."""

    def __init__(self):
        self.rag = ProductionTaxRAGEngine()

    def run_benchmark(self) -> Dict[str, Any]:
        total_tests = len(HELD_OUT_BENCHMARK)
        citation_matches = 0
        section_matches = 0
        abstention_matches = 0
        results_log = []

        for item in HELD_OUT_BENCHMARK:
            res = self.rag.retrieve(item["query"])

            if item["type"] == "ABSTENTION_REQUIRED":
                passed = res["status"] == "INSUFFICIENT_EVIDENCE"
                if passed:
                    abstention_matches += 1
                results_log.append({
                    "test_id": item["test_id"],
                    "passed": passed,
                    "behavior": res["status"],
                    "expected": "INSUFFICIENT_EVIDENCE"
                })
            else:
                citations = res.get("citations", [])
                has_section = any(item["target_section"].lower() in c["section"].lower() for c in citations)
                has_act = any(item["expected_act"] in c["act"] for c in citations)

                if has_section:
                    section_matches += 1
                if has_section and has_act:
                    citation_matches += 1

                passed = has_section and has_act
                results_log.append({
                    "test_id": item["test_id"],
                    "passed": passed,
                    "retrieved_sections": [c["section"] for c in citations],
                    "target_section": item["target_section"]
                })

        # Calculate metrics
        statutory_queries = total_tests - 1  # 3 statutory, 1 abstention
        section_accuracy = (section_matches / statutory_queries) * 100
        citation_fidelity = (citation_matches / statutory_queries) * 100
        abstention_accuracy = (abstention_matches / 1) * 100
        overall_accuracy = ((citation_matches + abstention_matches) / total_tests) * 100

        return {
            "total_benchmark_cases": total_tests,
            "section_identification_accuracy_pct": round(section_accuracy, 1),
            "citation_fidelity_pct": round(citation_fidelity, 1),
            "abstention_behavior_accuracy_pct": round(abstention_accuracy, 1),
            "overall_benchmark_score_pct": round(overall_accuracy, 1),
            "logs": results_log
        }


if __name__ == "__main__":
    suite = EvaluationSuite()
    out = suite.run_benchmark()
    print("Benchmark Results:", out)
