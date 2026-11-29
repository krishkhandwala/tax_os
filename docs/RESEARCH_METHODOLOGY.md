# TaxOS Research Methodology & Academic Grounding

## 1. Research Objectives

TaxOS tackles the critical challenges of applying Artificial Intelligence to taxation law:
1. **Hallucination Elimination**: Tax advice with fabricated section numbers or non-existent High Court judgments incurs severe financial and statutory liabilities.
2. **Computational Exactitude**: LLMs cannot perform arithmetic reliably. Arithmetic must be handled by symbolic, deterministic rule graphs.
3. **Temporal Sensitivity**: Taxation laws change annually with each Union Budget / Finance Act. Systems must dynamically filter provisions by the assessee's relevant Assessment Year.

---

## 2. Benchmark Initiative: TAXBENCH-INDIA

TaxOS establishes the benchmark framework **TAXBENCH-INDIA** across seven performance dimensions:

1. **Citation Precision**: Proportion of statutory section references that directly exist in the relevant Finance Act.
2. **Retrieval Recall@K**: Precision of hybrid BM25 + dense vector search in retrieving operative clauses.
3. **Calculation Determinism**: 100% adherence to audited ground-truth tax computations across complex slab and surcharge thresholds.
4. **Classification Macro-F1**: Precision and recall across 16 statutory transaction categories (PGBP, CapEx, TDS sections).
5. **GSTR-2B Invoice Matching Precision**: Accuracy in detecting Section 16(2)(aa) variances and blocked ITC under Section 17(5).
6. **Self-RAG Reflection Accuracy**: Correct assignment of `[Retrieve]`, `[IsREL]`, and `[IsSUP]` tokens.
7. **DAG Invalidation Latency**: Sub-millisecond reactive recalculation of downstream digital twin nodes upon transaction edits.

---

## 3. Dataset Architecture: ITTID

The internal dataset initiative **Indian Tax Transaction Intelligence Dataset (ITTID)** consists of:
- **3,000+** Synthetic and expert-reviewed transaction classification pairs.
- **1,000+** Extracted invoice and TDS certificate field sets (Form 16, 26AS, AIS/TIS).
- **2,000+** GST reconciliation pairs matching purchase registers to GSTR-2B.
- **500+** Validated statutory retrieval queries spanning the Income-tax Act, 1961, Income-tax Act, 2025, and CGST Act, 2017.
