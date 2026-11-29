from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.user import User
from app.schemas.gst import (
    GSTReconciliationRequest,
    GSTReconciliationResponse,
    GSTInvoiceDTO
)
from app.services.gst.reconciler import reconcile_gst_invoices

router = APIRouter()

@router.post("/reconcile", response_model=GSTReconciliationResponse)
def reconcile_invoices(
    req: GSTReconciliationRequest,
    current_user: User = Depends(get_current_user)
):
    return reconcile_gst_invoices(req)

@router.get("/sample-data")
def get_sample_gst_data():
    invoices_books = [
        GSTInvoiceDTO(
            source="PURCHASE_REGISTER",
            supplier_gstin="27AABCU9603R1ZM",
            supplier_name="Acme Infotech Ltd",
            invoice_number="INV/2024/001",
            invoice_date="2024-09-05",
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
            supplier_name="Express Logistics Pvt Ltd",
            invoice_number="EL-2024-44",
            invoice_date="2024-09-12",
            invoice_value=59000.0,
            taxable_value=50000.0,
            igst_amount=0.0,
            cgst_amount=4500.0,
            sgst_amount=4500.0,
            itc_eligibility="ELIGIBLE"
        ),
        GSTInvoiceDTO(
            source="PURCHASE_REGISTER",
            supplier_gstin="27AAAPL5544J1ZQ",
            supplier_name="Grand Imperial Catering",
            invoice_number="CAT-992",
            invoice_date="2024-09-18",
            invoice_value=28000.0,
            taxable_value=25000.0,
            igst_amount=0.0,
            cgst_amount=1500.0,
            sgst_amount=1500.0,
            itc_eligibility="BLOCKED_17_5" # Food & catering
        ),
        GSTInvoiceDTO(
            source="PURCHASE_REGISTER",
            supplier_gstin="27BBBBB1111A1Z9",
            supplier_name="Apex Office Supplies",
            invoice_number="APX-7712",
            invoice_date="2024-09-22",
            invoice_value=14160.0,
            taxable_value=12000.0,
            igst_amount=0.0,
            cgst_amount=1080.0,
            sgst_amount=1080.0,
            itc_eligibility="ELIGIBLE"
        )
    ]
    
    invoices_2b = [
        GSTInvoiceDTO(
            source="GSTR_2B",
            supplier_gstin="27AABCU9603R1ZM",
            supplier_name="Acme Infotech Ltd",
            invoice_number="INV-2024-001", # Exact match normalized
            invoice_date="2024-09-05",
            invoice_value=118000.0,
            taxable_value=100000.0,
            igst_amount=18000.0,
            cgst_amount=0.0,
            sgst_amount=0.0
        ),
        GSTInvoiceDTO(
            source="GSTR_2B",
            supplier_gstin="27AAAPL5544J1ZQ",
            supplier_name="Grand Imperial Catering",
            invoice_number="CAT-992",
            invoice_date="2024-09-18",
            invoice_value=28000.0,
            taxable_value=25000.0,
            igst_amount=0.0,
            cgst_amount=1500.0,
            sgst_amount=1500.0
        ),
        GSTInvoiceDTO(
            source="GSTR_2B",
            supplier_gstin="27BBBBB1111A1Z9",
            supplier_name="Apex Office Supplies",
            invoice_number="APX-7712",
            invoice_date="2024-09-22",
            invoice_value=14160.0,
            taxable_value=12000.0,
            igst_amount=0.0,
            cgst_amount=980.0, # Value mismatch!
            sgst_amount=980.0
        ),
        GSTInvoiceDTO(
            source="GSTR_2B",
            supplier_gstin="27CCCDE9999M1Z3",
            supplier_name="Cloud Host Network",
            invoice_number="CHN-102",
            invoice_date="2024-09-28",
            invoice_value=3540.0,
            taxable_value=3000.0,
            igst_amount=540.0,
            cgst_amount=0.0,
            sgst_amount=0.0
        )
    ]
    
    return {
        "tax_period": "092024",
        "invoices_books": invoices_books,
        "invoices_2b": invoices_2b
    }
