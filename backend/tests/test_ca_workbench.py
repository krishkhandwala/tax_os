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
