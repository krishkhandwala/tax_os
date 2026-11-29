# TaxOS API Documentation

## Base URL
`/api/v1`

## Interactive Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Authentication
JWT Bearer token passed in HTTP `Authorization` header:
```
Authorization: Bearer <access_token>
```

---

## 1. Authentication & Workspace Management

### `POST /api/v1/auth/register`
Register a new user account with default individual or organisation workspace.

### `POST /api/v1/auth/login`
Authenticate with email and password, returning JWT access token and user metadata.

### `GET /api/v1/auth/me`
Retrieve currently authenticated user profile and associated organisations.

### `POST /api/v1/auth/organisations`
Create a new organisation workspace (PAN, GSTIN, legal entity type).

---

## 2. Deterministic Tax Computation

### `POST /api/v1/tax/income/compute`
Execute deterministic Income Tax computation for specified financial year and regime.
**Request Body**:
```json
{
  "financial_year": "2024-25",
  "regime": "NEW",
  "salary_income": 1850000.0,
  "house_property_income": -200000.0,
  "other_sources_income": 45000.0,
  "capital_gains": {
    "stcg_111a": 75000.0,
    "ltcg_112a": 250000.0
  },
  "deductions_chapter_via": {
    "section_80c": 150000.0,
    "section_80d": 25000.0,
    "section_80ccd_1b": 50000.0
  },
  "tds_paid": 180000.0,
  "advance_tax_paid": 50000.0
}
```

### `POST /api/v1/tax/income/compare-regimes`
Run simultaneous calculations across Old Regime and New Regime (Sec 115BAC) under relevant Finance Act rules and output delta analysis.

### `POST /api/v1/tax/capital-gains/compute`
Detailed computation incorporating pre/post July 23, 2024 rates under Finance (No. 2) Act 2024.

---

## 3. AI Tax Analyst & Legal Research

### `POST /api/v1/research/query`
Submit a natural-language query to the Legal RAG Engine.
**Response**:
```json
{
  "query": "What is the tax rate on listed equity LTCG sold after Budget 2024?",
  "direct_answer": "Long-term capital gains under Section 112A from sale of listed equity shares after July 23, 2024 are taxed at 12.5% on gains exceeding Rs 1,25,000.",
  "statutory_provisions": [
    {
      "act": "Income-tax Act, 1961",
      "section": "112A",
      "amended_by": "Finance (No. 2) Act, 2024",
      "effective_from": "2024-07-23",
      "exemption_limit": 125000,
      "tax_rate_percent": 12.5
    }
  ],
  "transition_mapping_2025": {
    "act_2025_clause": "Clause 142",
    "status": "Transitional parity maintained"
  },
  "confidence_score": 0.99,
  "citations": [
    "Section 112A as substituted by Finance (No. 2) Act 2024, Gazette Notification No. 22/2024",
    "CBDT Circular No. 12/2024 dated August 14, 2024"
  ]
}
```

### `GET /api/v1/legal/provisions`
Filter statutory provisions by Act (`ITA_1961`, `ITA_2025`, `CGST_2017`), section number, or keyword.

### `GET /api/v1/legal/section-mapping`
Map provisions between Income-tax Act, 1961 and Income-tax Act, 2025.

---

## 4. Document Intelligence

### `POST /api/v1/documents/upload`
Upload tax documents (PDF, Excel, JPG, PNG). Triggers OCR, entity extraction, and checksum validation.

### `GET /api/v1/documents/{id}/extract`
Retrieve extracted key-value pairs (e.g. Gross Salary, Standard Deduction, Section 80C deductions, TDS deducted by employer) with confidence scores.

### `POST /api/v1/documents/cross-validate`
Cross-reconcile Form 16 vs Form 26AS vs AIS for salary and TDS alignment.

---

## 5. GST Intelligence & Reconciliation

### `POST /api/v1/gst/reconcile`
Submit Purchase Register and GSTR-2B data to perform deterministic invoice matching.

### `GET /api/v1/gst/reconciliations/{id}/discrepancies`
Retrieve categorized discrepancies (Value mismatch, Missing in 2B, Missing in Books, Blocked credit).

---

## 6. Tax Audit & Risk Intelligence

### `GET /api/v1/audit/findings`
Retrieve automated audit flags (high risk cash deposits, section limit violations, TDS credit mismatches).

### `POST /api/v1/audit/evaluate`
Trigger rule-based scan across all uploaded documents and calculation records.

---

## 7. Reports & Amendments

### `POST /api/v1/reports/computation-statement`
Generate printable financial tax computation summary in PDF/JSON format.

### `GET /api/v1/amendments/timeline`
Retrieve timeline of Finance Act changes, CBDT notifications, and their operational impact.
