"""
Automated Tests for CA Firm Workbench:
1. Real Tally-style Excel (.xlsx) parsing with title rows above header
2. Official GSTN GSTR-2B JSON parsing
3. Fuzzy invoice matching (INV/24-25/001 == 001), Missing in 2B, Missing in Books
4. MSME 43B(h) & TDS 40(a)(ia) integrated detection
5. Multi-tab Excel Working Paper (.xlsx) generation
"""

import io
import openpyxl
from backend.app.services.reconciliation.excel_parser import (
    parse_purchase_register_file,
    parse_gstr2b_file
)
from backend.app.services.reconciliation.ca_workbench import (
    generate_sample_purchase_xlsx,
    generate_sample_gstr2b_json,
    run_ca_purchase_audit,
    generate_working_paper_xlsx
)


def test_real_excel_and_gstr2b_json_end_to_end():
    xlsx_bytes = generate_sample_purchase_xlsx()
    json_bytes = generate_sample_gstr2b_json()

    parsed_books = parse_purchase_register_file(xlsx_bytes, "Sample_Tally_Purchase_Register.xlsx")
    assert parsed_books["detected_header_row"] == 4
    assert parsed_books["record_count"] == 5

    parsed_2b = parse_gstr2b_file(json_bytes, "Sample_Official_GSTR2B.json")
    assert parsed_2b["format"] == "OFFICIAL_GSTN_2B_JSON"
    assert parsed_2b["record_count"] == 5

    audit = run_ca_purchase_audit(
        client_id="CLI-APEX-001",
        books_invoices=parsed_books["records"],
        twob_invoices=parsed_2b["records"],
        tolerance=10.0
    )

    s = audit["summary"]
    # INV/24-25/001 matched fuzzily against '001', plus 004 & 005 = 3 matched
    assert s["matched_count"] == 3
    # INV/24-25/002 has tax variance (57,600 vs 54,000)
    assert s["mismatched_count"] == 1
    # INV/24-25/003 missing in 2B
    assert s["missing_in_2b_count"] == 1
    # AIR-SEP-994 is in 2B but missing in Books
    assert s["missing_in_books_count"] == 1
    # Kirloskar (INV 003) unpaid MSME > 45 days flagged
    assert s["msme_43bh_flag_count"] >= 1
    # Shardul Legal (INV 004, Rs 1.5L, 0 TDS) flagged u/s 194J / 40(a)(ia)
    assert s["tds_risk_flag_count"] >= 1
    # Vendor followups generated
    assert len(audit["vendor_followups"]) == 2

    # Export 5-sheet Excel Working Paper and validate with openpyxl
    wp_bytes = generate_working_paper_xlsx(audit)
    wb = openpyxl.load_workbook(io.BytesIO(wp_bytes))
    assert len(wb.sheetnames) == 5
    assert "Executive Summary" in wb.sheetnames
    assert "MSME 43B(h) & TDS" in wb.sheetnames
    wb.close()


def test_graph_self_rag_replaces_rigid_rules_with_precedent_exceptions():
    from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG
    rag = GraphAugmentedSelfRAG()

    # 1. Foreign SaaS software should NOT trigger blind TDS because Engineering Analysis (SC) is in the Graph
    saas = rag.infer_invoice_compliance(
        supplier_name="Microsoft Ireland Operations",
        description="Azure Cloud SaaS Subscription",
        taxable_value=145000.0,
        tds_deducted=0.0
    )
    assert saas["tds_inference"]["status"] == "EXEMPT_BY_SC_PRECEDENT"
    assert "JUDGMENT_ENG_ANALYSIS" in saas["tds_inference"]["graph_path"]

    # 2. MSME Wholesale Trader should hit CIRCULAR_MSME_TRADERS exception (0 disallowance)
    trader = rag.infer_invoice_compliance(
        supplier_name="Bharat Wholesale Trader",
        description="Retail & Wholesale Hardware Trading Supplies",
        taxable_value=200000.0,
        is_msme=True,
        days_outstanding=60
    )
    assert trader["msme_inference"]["status"] == "EXEMPT_TRADER_OM_2021"
    assert trader["msme_inference"]["tax_add_back_30pct"] == 0.0

    # 3. Domestic Legal Retainer should trigger 194J + 9(3) RCM cross-statute path
    legal = rag.infer_invoice_compliance(
        supplier_name="Shardul Legal & Advisory LLP",
        description="Corporate Legal Retainer",
        taxable_value=150000.0,
        tds_deducted=0.0
    )
    assert legal["tds_inference"]["status"] == "MISSING_TDS_RISK"
    assert legal["tds_inference"]["expected_tds"] == 15000.0
    assert any("9(3)" in p for p in legal["tds_inference"]["graph_path"])


def test_india_compliance_validators():
    from backend.app.services.reconciliation.india_compliance_validators import (
        compute_gstin_checksum,
        validate_gstin,
        validate_place_of_supply,
        check_blocked_itc_17_5
    )

    # Valid GSTIN with computed Luhn Mod-36 check digit
    base14 = "27AABCU9603R1Z"
    valid_gstin = base14 + compute_gstin_checksum(base14)
    res = validate_gstin(valid_gstin)
    assert res["valid"] is True
    assert res["state_name"] == "Maharashtra"
    assert res["entity_type"] == "Company"

    # Tampered last character must fail checksum
    bad = validate_gstin(base14 + ("0" if valid_gstin[-1] != "0" else "1"))
    assert bad["valid"] is False

    # Place-of-supply mismatch: Maharashtra -> Maharashtra charged IGST
    pos = validate_place_of_supply("27AAACA9988D1Z5", "27AAACB1234D1Z5", igst=18000.0, cgst=0.0, sgst=0.0)
    assert pos is not None and pos["issue_type"] == "WRONG_TAX_HEAD_INTRA_STATE"

    # Section 17(5) blocked credit on catering
    blk = check_blocked_itc_17_5("Team lunch and outdoor catering services", "Taj Catering")
    assert blk is not None and blk["issue_type"] == "BLOCKED_ITC_SEC_17_5"
