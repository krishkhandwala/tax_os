from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import date, datetime

class GSTInvoiceDTO(BaseModel):
    id: Optional[str] = None
    source: str # "PURCHASE_REGISTER" or "GSTR_2B"
    supplier_gstin: str
    supplier_name: str
    invoice_number: str
    invoice_date: str
    invoice_value: float
    taxable_value: float
    igst_amount: float
    cgst_amount: float
    sgst_amount: float
    itc_eligibility: str = "ELIGIBLE"
    match_status: Optional[str] = "UNMATCHED"

class GSTReconciliationRequest(BaseModel):
    tax_period: str = "092024" # MMyyyy
    tolerance_amount: float = 1.0 # INR tolerance for rounding
    invoices_books: List[GSTInvoiceDTO] = []
    invoices_2b: List[GSTInvoiceDTO] = []

class ReconciledPair(BaseModel):
    invoice_number: str
    supplier_gstin: str
    supplier_name: str
    books_value: Optional[float] = None
    gstr2b_value: Optional[float] = None
    variance: float = 0.0
    status: str # "MATCHED_EXACT", "VALUE_MISMATCH", "IN_BOOKS_ONLY", "IN_2B_ONLY", "BLOCKED_17_5"
    itc_action: str
    legal_rationale: str

class GSTReconciliationResponse(BaseModel):
    id: str
    tax_period: str
    total_books_invoices: int
    total_2b_invoices: int
    matched_count: int
    mismatched_count: int
    in_books_only_count: int
    in_2b_only_count: int
    total_books_itc: float
    total_2b_itc: float
    eligible_itc_claimable: float
    ineligible_or_blocked_itc: float
    reconciliation_pairs: List[ReconciledPair]
