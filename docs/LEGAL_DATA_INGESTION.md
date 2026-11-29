# Legal Data Ingestion Pipeline & Legislative Crosswalk

## 1. Statutory Scope

TaxOS maintains a strictly verified, versioned repository of Indian taxation statutes:

- **Income-tax Act, 1961** (Legacy active code)
- **Income-tax Act, 2025** (Proposed code & transitional commencement rules)
- **Income-tax Rules, 1962 & 2026**
- **Central Goods and Services Tax (CGST) Act, 2017**
- **Integrated Goods and Services Tax (IGST) Act, 2017**
- **Annual Finance Acts (Finance (No. 2) Act, 2024)**
- **CBDT & CBIC Circulars and Notifications**

---

## 2. Ingestion Stages & Integrity Controls

```
[Official Gazette / India Code]
       │
       ▼
[Checksum SHA-256 Validation]
       │
       ▼
[Clause-Level Text Parsing]
       │
       ▼
[Temporal Metadata Extraction (Effective Date, Applicable FY)]
       │
       ▼
[1961 vs 2025 Section Mapping]
       │
       ▼
[pgvector Dense Indexing + BM25 Lexical Inverted Index]
       │
       ▼
[CA Professional Verification Gate (STRICT)]
       │
       ▼
[Published to Live RAG & Legal Graph]
```

### Ingestion Rules:
1. **Source Authenticity**: Ingestion only pulls from verified government portals (`incometax.gov.in`, `indiacode.nic.in`, `cbic.gov.in`, `sci.gov.in`).
2. **Never Automatically Publish Unverified Changes**: All legal amendments require human verification before being marked as `VERIFIED` and incorporated into active tax calculations.
3. **Historical Versioning**: Past financial year rules remain immutable to allow historical assessments and recalculations.

---

## 3. Section Crosswalk Sample: 1961 vs 2025

| 1961 Section | 2025 Section | Subject | Key Difference |
|---|---|---|---|
| Section 115BAC | Section 202 | Concessional Tax Regime | New regime made statutory default with simplified deduction schedules |
| Section 112A | Section 198 | LTCG on Listed Equity | 12.5% rate unified, ₹1.25L exemption threshold |
| Section 16(ia) | Section 34 | Standard Deduction for Salaried Assessees | Cap elevated to ₹75,000 |
| Section 43B(h) | Section 78 | Deduction on Actual Payment to MSMEs | 45-day payment constraint maintained |
