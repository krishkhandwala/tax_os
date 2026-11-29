# TaxOS Testing & Validation Strategy

## Philosophy
In high-stakes tax software, arithmetic mistakes and hallucinatory legal quotes carry legal and financial penalties. TaxOS enforces a three-tiered testing methodology:

1. **Deterministic Arithmetic Tests**: Pure unit tests verifying all slab boundaries, rebate marginal calculations under Section 87A, surcharge tiers, cess compounding, and capital gains rules.
2. **Legal Provenance & Transition Verification**: Unit tests ensuring that statutory mappings (Income-tax Act 1961 vs 2025) maintain legal validity and that effective dates are strictly observed.
3. **Integration & Cross-Document Tests**: Validating Form 16 vs Form 26AS vs AIS cross-reconciliation, and GSTR-2B invoice matching tolerances.

---

## Running the Test Suite

### Running Backend Unit & Calculation Tests
```bash
cd backend
python -m pytest tests/ -v
```

### Key Test Suites Included

| Test File | Coverage |
|---|---|
| `test_income_tax_calculator.py` | Slabs for FY 2024-25 and FY 2025-26 under both Old and New regimes |
| `test_rebate_and_marginal_relief.py` | Section 87A rebate and marginal relief around the Rs 7,00,000 threshold |
| `test_capital_gains_engine.py` | Finance Act (No. 2) 2024 cutoff (July 23, 2024) rates for Sec 111A, 112A, and immovable property |
| `test_gst_reconciliation.py` | Deterministic invoice matching between purchase register and GSTR-2B |
| `test_document_extractor.py` | Form 16, 26AS and AIS parser accuracy and confidence validation |
| `test_legal_research_engine.py` | Statutory retrieval, provision mapping (1961 to 2025), and citation integrity |
| `test_audit_rules.py` | Rule-based compliance checks (Cash limits Sec 269SS/T, 80C caps, TDS mismatches) |
