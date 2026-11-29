# TaxOS System Architecture

## Overview
**TaxOS** is an enterprise-grade AI-powered tax intelligence, deterministic computation, and compliance platform tailored for the Indian taxation ecosystem. It covers Income Tax (including the legal transition between the Income-tax Act, 1961 and the Income-tax Act, 2025), GST reconciliation, tax document intelligence, audit risk detection, and legislative amendment tracking.

## Guiding Architectural Principles
1. **Zero-LLM Math**: The LLM is never used for arithmetic or statutory rule execution. All tax computations are performed by deterministic, testable Python calculation engines with full lineage and audit breakdown.
2. **Authoritative Legal Lineage**: Every legal reference, tax rate, and compliance rule is tethered to official gazette notifications, CBDT/CBIC circulars, or statutory sections. Outdated provisions are flagged; historical queries are supported.
3. **Multi-Tenant Security & Isolation**: Strict organisation-level data isolation, role-based access control (RBAC), encrypted document storage, and parameterized queries.
4. **Resilient Document Intelligence**: Hybrid OCR and structured parser architecture with confidence scoring, bounding coordinates, and human-in-the-loop review before entering computation pipelines.
5. **Modern Enterprise UI**: High-density, professional fintech aesthetic with deep navy/slate themes, crystal clear data hierarchy, and responsive feedback.

## High-Level Topology

```
+----------------------------------------------------------------------------------+
|                            TaxOS Frontend Application                            |
|                  Next.js App Router | TypeScript | Tailwind CSS                  |
|                 shadcn/ui | TanStack Query | Recharts | Lucide                   |
+----------------------------------------+-----------------------------------------+
                                         | REST / HTTPS
                                         v
+----------------------------------------------------------------------------------+
|                           TaxOS FastAPI Application                              |
|          OpenAPI v3 | Pydantic v2 | SQLAlchemy v2 | Dependency Injection         |
+-----+------------------+------------------+-------------------+------------------+
      |                  |                  |                   |
      v                  v                  v                   v
+-------------+  +---------------+  +-----------------+  +-------------------------+
| Computation |  | Legal Engine  |  | Document AI     |  | GST & Audit Engines     |
| - FY24-25   |  | - 1961/2025   |  | - Form 16 / 26AS|  | - 2B vs Register        |
| - FY25-26   |  | - RAG / Vector|  | - AIS / TIS     |  | - Section 16(2) ITC     |
| - Cap Gains |  | - Citations   |  | - Invoices      |  | - 25+ Rule Audit Checks |
+------+------+  +-------+-------+  +--------+--------+  +------------+------------+
       |                 |                   |                        |
       +-----------------+-------------------+------------------------+
                                         |
                                         v
+----------------------------------------------------------------------------------+
|                            Database & Storage Layer                              |
|           PostgreSQL / SQLite Compatible | S3/Local Vault | Redis Cache          |
+----------------------------------------------------------------------------------+
```

## Module Specifications

### 1. Deterministic Tax Computation
- **Rules Repository**: Versioned JSON/Python rule definitions for FY 2023-24, FY 2024-25, FY 2025-26.
- **Old vs. New Regime Comparison**: Automatically calculates deductions (80C, 80D, 80CCD(1B), 24(b), 10(13A) HRA, Standard Deduction) and computes comparative tax liabilities, showing optimal choice and savings.
- **Capital Gains Engine**:
  - Handles the Finance Act (No. 2) 2024 cutoff (July 23, 2024).
  - Short-term listed equity (Sec 111A) at 15% pre-cutoff, 20% post-cutoff.
  - Long-term listed equity (Sec 112A) at 10% pre-cutoff, 12.5% post-cutoff, with Rs 1.25 Lakh exemption.
  - Real estate / unlisted shares post-July 23, 2024 at 12.5% without indexation (or optional grandfathering where eligible).
- **Marginal Relief Engine**: Precise formula implementation for rebate thresholds (Sec 87A) and surcharge transitions (Rs 50 Lakhs, 1 Crore, 2 Crores, 5 Crores).

### 2. Legal Knowledge Base & RAG Pipeline
- Supports dual indexing: Income-tax Act, 1961 and Income-tax Act, 2025.
- Automated mapping table linking legacy sections to new proposed provisions.
- Citation validator checks section numbers against official taxonomy before returning answers.

### 3. Document Intelligence
- Handles PDF, scanned PDF, Excel, and images.
- Extracts Form 16 Part A & Part B, Form 26AS TDS credits, and AIS entries.
- Cross-reconciles Form 16 TDS with 26AS and AIS to detect discrepancies before return generation.

### 4. GST Intelligence & Reconciliation
- Parses Purchase Register and GSTR-2B datasets.
- 5-way status classification: `MATCHED`, `VALUE_MISMATCH`, `IN_BOOKS_ONLY`, `IN_2B_ONLY`, `INELIGIBLE_ITC`.
- Section 16(2) check: 180-day payment rule, GSTR-1 filing status of vendor, active GSTIN check.

### 5. Audit & Risk Analysis
- Automated execution of 25+ rule-based checks:
  - Cash transaction limits (Sec 269SS, Sec 269T).
  - Presumptive taxation threshold eligibility (Sec 44AD / 44ADA).
  - High-value credit card / property transactions reported in SFT.
  - Advance tax installment compliance (Sec 234B & 234C interest).
