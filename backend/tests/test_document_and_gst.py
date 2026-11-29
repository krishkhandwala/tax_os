import pytest
from app.services.document_ai.extractor import parse_tax_document
from app.services.document_ai.cross_validator import reconcile_documents
from app.services.gst.reconciler import reconcile_gst_invoices
from app.schemas.gst import GSTInvoiceDTO, GSTReconciliationRequest

def test_form_16_extraction():
    sample_text = """
    Certificate under section 203 of the Income-tax Act, 1961
    PAN of the Employee: ABCDE1234F
    TAN of the Employer: DELA12345B
    1. Gross Salary as per provisions contained in section 17(1): Rs. 18,50,000.00
    2. Less: Standard deduction under section 16(ia): Rs. 75,000.00
    3. Aggregate of deductible amount under Chapter VI-A: Rs. 1,50,000.00
    4. Total tax deducted and deposited: Rs. 2,15,400.00
    """
    res = parse_tax_document("Form_16_Part_B.pdf", sample_text)
    assert res["doc_type"] == "FORM_16"
    assert res["confidence_score"] > 0.90
    
    fields = {f["field_key"]: f["field_value"] for f in res["fields"]}
    assert fields["employee_pan"] == "ABCDE1234F"
    assert fields["gross_salary_sec_17_1"] == "1850000.00"
    assert fields["standard_deduction"] == "75000.00"
    assert fields["total_tds_deducted"] == "215400.00"

def test_cross_document_reconciliation_detects_tds_shortage():
    # Employer deducted 2.15L on Form 16, but only 1.80L is deposited in 26AS
    f16 = {"tds_salary": 215400.0, "gross_salary": 1850000.0}
    f26 = {"tds_salary": 180000.0, "interest_income": 45000.0}
    ais = {"salary_income": 1850000.0, "interest_income": 45000.0}
    
    recon = reconcile_documents(f16, f26, ais)
    assert recon.detected_risks_count >= 1
    assert recon.overall_match_status in ["ACTION_REQUIRED", "CRITICAL_ATTENTION"]
    tds_item = next(i for i in recon.items if "Salary TDS" in i.parameter)
    assert tds_item.status == "CRITICAL_VARIANCE"
    assert tds_item.variance == 35400.0

def test_gst_reconciliation_exact_and_unmatched():
    inv_books = [
        GSTInvoiceDTO(
            source="PURCHASE_REGISTER",
            supplier_gstin="27AABCU9603R1ZM",
            supplier_name="Acme Tech Solutions",
            invoice_number="INV/2024/091",
            invoice_date="2024-09-12",
            invoice_value=118000.0,
            taxable_value=100000.0,
            igst_amount=18000.0,
            cgst_amount=0.0,
            sgst_amount=0.0,
            itc_eligibility="ELIGIBLE"
        ),
        GSTInvoiceDTO(
            source="PURCHASE_REGISTER",
            supplier_gstin="27XYZPA1234K1Z0",
            supplier_name="Quick Logistics",
            invoice_number="QL-882",
            invoice_date="2024-09-15",
            invoice_value=23600.0,
            taxable_value=20000.0,
            igst_amount=0.0,
            cgst_amount=1800.0,
            sgst_amount=1800.0,
            itc_eligibility="ELIGIBLE"
        )
    ]
    
    # In 2B: Acme is present (exact match), Quick Logistics is missing (unfiled)
    inv_2b = [
        GSTInvoiceDTO(
            source="GSTR_2B",
            supplier_gstin="27AABCU9603R1ZM",
            supplier_name="Acme Tech Solutions",
            invoice_number="INV-2024-091", # slightly different formatting, normalized matching handles it!
            invoice_date="2024-09-12",
            invoice_value=118000.0,
            taxable_value=100000.0,
            igst_amount=18000.0,
            cgst_amount=0.0,
            sgst_amount=0.0
        )
    ]
    
    req = GSTReconciliationRequest(
        tax_period="092024",
        tolerance_amount=1.0,
        invoices_books=inv_books,
        invoices_2b=inv_2b
    )
    
    res = reconcile_gst_invoices(req)
    assert res.matched_count == 1
    assert res.in_books_only_count == 1
    assert res.eligible_itc_claimable == 18000.0
    
    # Check that Acme was matched despite punctuation diffs
    acme_pair = next(p for p in res.reconciliation_pairs if "27AABCU9603R1ZM" in p.supplier_gstin)
    assert acme_pair.status == "MATCHED_EXACT"
    
    # Check that Quick Logistics was flagged as in books only
    ql_pair = next(p for p in res.reconciliation_pairs if "27XYZPA1234K1Z0" in p.supplier_gstin)
    assert ql_pair.status == "IN_BOOKS_ONLY"
