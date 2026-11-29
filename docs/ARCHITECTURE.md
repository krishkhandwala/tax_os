# TaxOS System Architecture & Design Specification

TaxOS is India's Intelligent Tax Research, Computation & Compliance Platform, combining an **Adaptive Tax Digital Twin**, **Transaction Intelligence Graph**, **Deterministic Computation Rules**, and **Neuro-Symbolic Legal AI**.

---

## 1. Overall System Architecture

```mermaid
flowchart TD
    subgraph ClientLayer["Frontend Layer (Next.js 14 App Router)"]
        UI_Dash["Executive Dashboard"]
        UI_Twin["Adaptive Digital Twin"]
        UI_Txn["Transaction Intelligence"]
        UI_Analyst["AI Tax Analyst (Self-RAG)"]
        UI_Calc["Deterministic S.115BAC Calculator"]
        UI_Sim["Counterfactual Scenario Simulator"]
        UI_GST["GST 2B Reconciler"]
    end

    subgraph APILayer["FastAPI Enterprise Gateway (Python 3.10+)"]
        Auth["JWT & Multi-Tenant RBAC"]
        Router_Twin["/api/v1/digital-twin"]
        Router_Txn["/api/v1/transactions"]
        Router_Tax["/api/v1/tax"]
        Router_Sim["/api/v1/simulations"]
        Router_Research["/api/v1/research"]
        Router_GST["/api/v1/gst"]
    end

    subgraph CoreEngines["Core Computational & Reasoning Engines"]
        DT_Engine["Adaptive Tax Digital Twin (DAG State Machine)"]
        Det_Calc["Deterministic Tax Rules Engine (FA 2024 / AY 2025-26)"]
        Txn_AI["Transaction Intelligence & Entity Resolution"]
        Legal_RAG["Self-RAG & Legal GraphRAG Engine"]
        Sim_Engine["Counterfactual What-If Simulator"]
        GST_Rec["Section 16(2)(aa) Reconciler"]
    end

    subgraph DataLayer["Persistence & Vector Infrastructure"]
        PG["PostgreSQL (Relational Schemas)"]
        PGV["pgvector (Statutory Bare Act Embeddings)"]
        PyTorchModel["PyTorch IndianTaxNeuralClassifier (.pt)"]
        Redis["Redis (Cache & Task Queues)"]
    end

    ClientLayer --> APILayer
    APILayer --> CoreEngines
    CoreEngines --> DataLayer
```

---

## 2. Financial Data & Document Ingestion Pipeline

```mermaid
flowchart LR
    DocUpload["Financial Document / Statement"] --> Parser["PyMuPDF / OCR Parser"]
    Parser --> Clean["Table & Field Extraction"]
    Clean --> EntityRes["Entity Resolution (PAN / GSTIN Matching)"]
    EntityRes --> Classifier["Neuro-Symbolic Classifier"]
    Classifier --> TwinUpdate["Update Digital Twin Nodes"]
    TwinUpdate --> AuditTrail["Append Immutable Audit Event"]
```

---

## 3. Transaction Intelligence & Entity Resolution

```mermaid
flowchart TD
    RawTxn["Raw Bank / ERP Transaction"] --> Preprocess["Text Normalization & Amount Parsing"]
    Preprocess --> Heuristics["Statutory Keyword & Threshold Screener"]
    Heuristics --> FinBERT["Transformer Intent Classifier"]
    FinBERT --> SectionMap["Statutory Provision Mapping (S. 37, 194J, 32, 194-I)"]
    SectionMap --> TDSRules{"TDS Applicable?"}
    TDSRules -- Yes --> FlagTDS["Flag TDS Rate & 40(a)(ia) Compliance"]
    TDSRules -- No --> FlagITC["Check GST S. 17(5) Blocked Credit"]
    FlagTDS --> StoredTxn["Persist Transaction with Evidence Links"]
    FlagITC --> StoredTxn
```

---

## 4. Legal Reasoning & Self-RAG Retrieval Pipeline

```mermaid
sequenceDiagram
    autonumber
    actor TaxProfessional as "Tax Professional"
    participant Gateway as "FastAPI Gateway"
    participant SelfRAG as "Self-RAG Controller"
    participant LegalGraph as "Legal GraphRAG"
    participant IRAC as "IRAC Reasoning Engine"
    participant BareAct as "Statutory Repository"

    TaxProfessional->>Gateway: Submit Legal Query (e.g., LTCG S.112A)
    Gateway->>SelfRAG: Evaluate Query Intent
    SelfRAG->>SelfRAG: Emit Reflection Token: [Retrieve: YES]
    SelfRAG->>LegalGraph: Multi-Hop Section Traversal (112A -> 115BAC -> Budget 2024)
    LegalGraph->>BareAct: Fetch Verified Text & Circulars
    BareAct-->>SelfRAG: Return Statutorily Verified Clauses
    SelfRAG->>SelfRAG: Emit Reflection Token: [IsSUP: CONTEXTUAL]
    SelfRAG->>IRAC: Synthesize Structured Legal Opinion (Issue, Rule, Application, Conclusion)
    IRAC-->>Gateway: Verified Opinion + Hyperlinked Bare Act Citations
    Gateway-->>TaxProfessional: Render Answer with Verification Badges
```

---

## 5. Adaptive Tax Digital Twin Reactive Updates (DAG)

```mermaid
flowchart TD
    subgraph Inputs["1. Modified Transaction Input"]
        TxnDelta["New Expense Added: ₹3,50,000"]
    end

    subgraph DAG["2. Selective Dependency Invalidation"]
        NodeSales["NODE_SALES (Unchanged)"]
        NodeExp["NODE_EXPENSES (Modified: +₹3.5L)"]
        NodeNetPGBP["NODE_NET_PGBP (Invalidated)"]
        Node115BAC["NODE_115BAC_SLAB (Invalidated)"]
        NodeTDS["NODE_TDS_CREDIT (Unchanged)"]
        NodePayable["NODE_NET_PAYABLE (Invalidated)"]

        NodeSales --> NodeNetPGBP
        NodeExp --> NodeNetPGBP
        NodeNetPGBP --> Node115BAC
        Node115BAC --> NodePayable
        NodeTDS --> NodePayable
    end

    subgraph Output["3. Reactive Output"]
        Recomp["Deterministic Recalculation in 0.55 ms"]
        Alert["Updated Tax Liability: -₹1,05,000"]
    end

    Inputs --> NodeExp
    DAG --> Recomp
    Recomp --> Alert
```

---

## 6. Legislative Amendment Impact Analysis (1961 vs 2025)

```mermaid
flowchart TD
    OfficialNotice["Official CBDT / Gazette Publication"] --> IngestAmendment["Ingest Amendment Notice"]
    IngestAmendment --> Diff["Diff Against Verified Bare Act Text"]
    Diff --> Crosswalk["Check 1961 vs 2025 Crosswalk (e.g., S. 115BAC -> S. 202)"]
    Crosswalk --> TaxRuleImpact{"Affects Calculation Rule?"}
    TaxRuleImpact -- Yes --> UpdateRule["Version Tax Calculation Module"]
    TaxRuleImpact -- No --> UpdateCompliance["Update Compliance Calendar Check"]
    UpdateRule --> ProfileScanner["Scan Taxpayer Digital Twins for Exposure"]
    ProfileScanner --> CAAlert["Generate Client Impact Advisory Notice"]
```

---

## 7. Counterfactual Tax Simulation Engine

```mermaid
flowchart LR
    subgraph Baseline["Baseline State"]
        BaseInc["Gross Business Income"]
        BaseTax["Current S. 115BAC Liability"]
    end

    subgraph AlternativeHypothesis["Alternative Scenario"]
        CapEx["CapEx Investment: ₹20 Lakhs"]
        Sec32["Section 32(1)(ii) @ 15%"]
        Sec32a["Section 32(1)(iia) @ 20% Addl Dep"]
        Conditions{"180-Day Put To Use Satisfied?"}
    end

    subgraph Solver["Deterministic Solver"]
        TaxShield["Calculate Tax Shield Differential"]
        CashImpact["Calculate Net First-Year Cash Outflow"]
        Checklist["Statutory Condition Checklist"]
    end

    BaseInc --> Solver
    CapEx --> Conditions
    Conditions --> Sec32
    Conditions --> Sec32a
    Sec32 --> TaxShield
    Sec32a --> TaxShield
    Solver --> CashImpact
    Solver --> Checklist
```

---

## 8. Multi-Agent Orchestration Architecture

```mermaid
flowchart TD
    Orchestrator["TaxOS Master Orchestrator"] --> DocAgent["Document Intelligence Agent"]
    Orchestrator --> TxnAgent["Transaction Intelligence Agent"]
    Orchestrator --> LegalAgent["Legal Research Agent"]
    Orchestrator --> TaxAgent["Deterministic Tax Computation Agent"]
    Orchestrator --> GSTAgent["GST Reconciliation Agent"]
    Orchestrator --> AuditAgent["Statutory Audit Screening Agent"]
    Orchestrator --> SimAgent["Counterfactual Simulation Agent"]

    DocAgent --> ValLayer["Independent Validation & Evidence Linking Layer"]
    TxnAgent --> ValLayer
    LegalAgent --> ValLayer
    TaxAgent --> ValLayer
    GSTAgent --> ValLayer
    AuditAgent --> ValLayer
    SimAgent --> ValLayer

    ValLayer --> VerifiedOutput["Audit-Ready Certified Output"]
```
