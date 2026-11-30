# TaxOS Architecture: Temporal Knowledge Graph & Self-RAG Engine

> **Document Version**: 1.0.0  
> **Topic**: Graph-Augmented Self-Reflective Retrieval-Augmented Generation (Graph + Self-RAG) for Indian Taxation  
> **Implementation References**: `backend/knowledge_graph/graph.py`, `backend/app/services/ai_engine/self_rag.py`, `backend/retrieval/engine.py`

---

## 1. Executive Summary

Standard Vector-Search RAG architectures fail in financial and legal compliance for two fundamental reasons:
1. **Legal statutes are deeply relational and hierarchical**, not flat semantic text. A single question on deduction disallowance under Section 43B(h) requires understanding relationships across two different statutory acts (*Income Tax Act, 1961* and *MSMED Act, 2006*), court judgments, and specific effective dates.
2. **Generative LLMs hallucinate numbers and tax rates** unless constrained by an active critique mechanism that validates every assertion before outputting it.

**TaxOS resolves this by uniting two technologies**:
* **Temporal Legal Knowledge Graph**: Maps statutory Acts, Sections, Amendments, Rules, and Supreme Court rulings as an interconnected relational graph with temporal version filtering.
* **Self-RAG (Self-Reflective RAG)**: Implements the ICLR 2024 framework (Asai et al.) using explicit reflection critique tokens (`[Retrieve]`, `[IsREL]`, `[IsSUP]`, `[IsUSE]`) to gate retrieval, score passage relevance, verify ground-truth support, and eradicate hallucinations.

---

## 2. System Architecture & End-to-End Flow

```mermaid
flowchart TD
    UserQuery["User Legal / Tax Query"] --> RetGating{"Step 1: [Retrieve: YES/NO]<br/>Adaptive Gating"}
    
    RetGating -- "NO (Pure Arithmetic)" --> PureCalc["Deterministic Tax Calculator<br/>(backend/tax_engine/)"]
    RetGating -- "YES (Statutory / Compliance)" --> GraphSearch["Step 2: Temporal Graph Traversal<br/>(backend/knowledge_graph/)"]
    
    GraphSearch --> TempFilter["Temporal FY Filter<br/>(e.g., FY 2024-25 vs FY 2026-27)"]
    TempFilter --> MultiHop["Multi-Hop Relational Traversal<br/>(Sections, Rules, Precedents)"]
    
    MultiHop --> IsRelCritique{"Step 3: [IsREL: Score]<br/>Relevance Critique"}
    IsRelCritique -- "Score < 0.25" --> Abstain["Abstention Signal<br/>[INSUFFICIENT_EVIDENCE]"]
    IsRelCritique -- "Score >= 0.25" --> GenDraft["Step 4: Draft Generation<br/>(Qwen2.5-1.5B LoRA Adapter)"]
    
    GenDraft --> IsSupCritique{"Step 5: [IsSUP: Support]<br/>Faithfulness Critique"}
    IsSupCritique -- "Hallucination Detected" --> Regenerate["Suppress & Re-anchor to Bare Act"]
    IsSupCritique -- "Fully Supported" --> IsUseCritique{"Step 6: [IsUSE: 1-5]<br/>Utility Scoring"}
    
    IsUseCritique --> FinalAnswer["Final Verified Legal Opinion<br/>+ Traceable Bare Act Citations"]
```

---

## 3. The Temporal Knowledge Graph Layer

The Knowledge Graph (`backend/knowledge_graph/graph.py`) structures Indian taxation into a typed property graph:

### 3.1 Node Taxonomy
* **`ACT`**: Bare Acts enacted by Parliament (e.g., *Income-tax Act, 1961*, *CGST Act, 2017*, *MSMED Act, 2006*).
* **`FINANCE_ACT`**: Annual legislative amendments (e.g., *Finance (No. 2) Act, 2024*).
* **`SECTION`**: Primary statutory provisions (e.g., *Section 115BAC*, *Section 112A*, *Section 43B*, *Section 32*).
* **`SUBSECTION` & `CLAUSE`**: Specific operational clauses (e.g., *Section 43B(h)*, *Section 16(2)(aa)*, *Section 16(ia)*).
* **`RULE`**: Subordinate legislation (e.g., *Income-tax Rules 1962 Rule 37BA*, *CGST Rules 2017 Rule 36(4)*).
* **`JUDGMENT`**: Landmark Supreme Court and High Court rulings (e.g., *Checkmate Services*, *Engineering Analysis*).

### 3.2 Edge Taxonomy (Statutory Relationships)
* `AMENDED_BY`: Tracks legislative changes (e.g., *Section 112A* `AMENDED_BY` *Finance (No. 2) Act, 2024* raising threshold to ₹1.25L and rate to 12.5%).
* `REFERENCES`: Cross-statute statutory dependencies (e.g., *Section 43B(h)* `REFERENCES` *Section 15 MSMED Act*).
* `INTERPRETED_BY`: Case law precedent binding (e.g., *Section 36(1)(va)* `INTERPRETED_BY` *Checkmate Services (SC 2022)*).
* `DEPENDS_ON`: Operational compliance prerequisites (e.g., *Section 16(2)(aa) ITC* `DEPENDS_ON` *Section 37 GSTR-1*).

### 3.3 Temporal Validity Filtering
A major flaw in standard AI is retrieving provisions that only take effect in future years or applying repealed provisions to current assessments.

TaxOS graph nodes contain `effective_from` and `effective_until` timestamps:
```python
def get_temporal_view(self, target_fy: str) -> List[Dict[str, Any]]:
    # Ensures laws effective only in FY 2026-27 are strictly excluded when evaluating FY 2024-25
    year_end = f"20{target_fy.split('-')[1]}-03-31"
    return [
        node for node in self.nodes.values()
        if node["effective_from"] <= year_end and 
        (not node["effective_until"] or node["effective_until"] >= f"20{target_fy.split('-')[0]}-04-01")
    ]
```

---

## 4. The Self-RAG Reflection Engine

Implemented in `backend/app/services/ai_engine/self_rag.py`, the engine intercepts queries and evaluates both input retrieval needs and output faithfulness:

### 4.1 Token 1: `[Retrieve: YES/NO]` (Adaptive Gating)
Prevents wasting retrieval and LLM cycles on pure arithmetic or definitional queries:
* Query: *"Compute tax on ₹15,00,000 under Section 115BAC"*  
  `[Retrieve: NO]` -> Directly dispatched to the deterministic Python calculator (`backend/tax_engine/engine.py`).
* Query: *"Can we claim depreciation on second-hand imported machinery?"*  
  `[Retrieve: YES]` -> Dispatched to Knowledge Graph & Bare Act retriever.

### 4.2 Token 2: `[IsREL: score]` (Passage Relevance)
Computes the statutory relevance of retrieved legal chunks to the query:
* Analyzes keyword intersections and section number citations.
* If all passages score below the threshold (`< 0.25`), the system emits `[INSUFFICIENT_EVIDENCE]` and halts rather than inventing legal rules.

### 4.3 Token 3: `[IsSUP: FullySupported / Hallucination]` (Faithfulness Critique)
The core defense against hallucinated tax rules:
* Extracts every cited Section number and Rupee/Percentage figure in the generated draft.
* Cross-checks each figure against the retrieved Bare Act text.
* If a model claims *"Section 43B(h) allows 60 days payment"*, the `[IsSUP]` validator detects that the Bare Act text only mentions 15 or 45 days, immediately flagging the statement as `[IsSUP: HALLUCINATION]` and regenerating the text.

### 4.4 Token 4: `[IsUSE: 1-5]` (Utility Scoring)
Evaluates whether the output provides an actionable legal answer with:
* Clear determination (Allowable / Disallowed / Penalty applicable).
* Statutory provision references.
* Exact compliance timelines.

---

## 5. End-to-End Query Walkthrough

### Example Query:
> *"We delayed payment of ₹12,00,000 to a registered micro enterprise vendor by 55 days in FY 2024-25. Can we claim this deduction if we pay before filing our tax return under Section 139(1)?"*

1. **Step 1: Adaptive Gating (`[Retrieve: YES]`)**:
   Recognizes complex legal conditions and disallowance rules.
2. **Step 2: Knowledge Graph Traversal**:
   * Finds Node: `Section 43B(h)`.
   * Traverses edge `REFERENCES` -> `MSMED Act, 2006 (Section 15)`.
   * Identifies statutory time limit: 45 days (with agreement) or 15 days (without agreement).
   * Identifies statutory exception: The proviso allowing payment before Section 139(1) return filing date **expressly does not apply** to clause (h).
3. **Step 3: `[IsREL]` Passage Scoring**:
   Retrieved text from Finance Act, 2023 matches with `Relevance Score: 0.92`.
4. **Step 4: Draft Generation**:
   Generates structured advice referencing Section 43B(h) and MSMED Section 15.
5. **Step 5: `[IsSUP]` Critique**:
   Verifies that ₹12 Lakh, 45-day cap, and Section 43B(h) are strictly present in the statutory context. Emits `[IsSUP: FULLY_SUPPORTED]`.
6. **Step 6: Mathematical Proof Disallowance**:
   Passes ₹12,00,000 add-back to `DeterministicTaxEngine`, calculating the exact tax penalty (₹12,00,000 × 25% or 30% = ₹3,00,000 to ₹3,60,000 tax add-back).

---

## 6. Implementation Codebase Mapping

| Component | File Path | Primary Function |
| :--- | :--- | :--- |
| **Temporal Knowledge Graph** | [graph.py](file:///c:/Users/Krish%20Khandwala/Downloads/tax_os/backend/knowledge_graph/graph.py) | Relational statutory nodes, edges, and temporal FY filtering |
| **Self-RAG Reflection Engine** | [self_rag.py](file:///c:/Users/Krish%20Khandwala/Downloads/tax_os/backend/app/services/ai_engine/self_rag.py) | Four-token reflection critique (`[Retrieve]`, `[IsREL]`, `[IsSUP]`, `[IsUSE]`) |
| **Statutory RAG Retriever** | [engine.py](file:///c:/Users/Krish%20Khandwala/Downloads/tax_os/backend/retrieval/engine.py) | Section-aware chunking and explicit abstention engine |
| **Deterministic Calculator** | [engine.py](file:///c:/Users/Krish%20Khandwala/Downloads/tax_os/backend/tax_engine/engine.py) | Zero-hallucination math for 115BAC, Capital Gains, TDS, and GST |
| **Evaluation Benchmark** | [benchmark.py](file:///c:/Users/Krish%20Khandwala/Downloads/tax_os/backend/evaluation/benchmark.py) | Automated test suite verifying citation fidelity and abstention |
