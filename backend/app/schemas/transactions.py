from typing import Optional, List, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel, Field
from enum import Enum

class TransactionType(str, Enum):
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"
    CAPEX = "CAPEX"
    TRANSFER = "TRANSFER"
    TAX_PAYMENT = "TAX_PAYMENT"

class CandidateCategory(str, Enum):
    SALARY_192 = "SALARY_192"
    PROFESSIONAL_FEES_194J = "PROFESSIONAL_FEES_194J"
    CONTRACTOR_PAYMENT_194C = "CONTRACTOR_PAYMENT_194C"
    RENT_COMMERCIAL_194I = "RENT_COMMERCIAL_194I"
    RENT_RESIDENTIAL = "RENT_RESIDENTIAL"
    SOFTWARE_SUBSCRIPTION = "SOFTWARE_SUBSCRIPTION"
    CAPITAL_ASSET_MACHINERY = "CAPITAL_ASSET_MACHINERY"
    OFFICE_SUPPLIES = "OFFICE_SUPPLIES"
    TRAVEL_CONVEYANCE = "TRAVEL_CONVEYANCE"
    LEGAL_EXPENSES = "LEGAL_EXPENSES"
    BANK_CHARGES = "BANK_CHARGES"
    INTEREST_INCOME_56 = "INTEREST_INCOME_56"
    SALES_REVENUE = "SALES_REVENUE"
    DIVIDEND_INCOME = "DIVIDEND_INCOME"
    GST_INPUT_SERVICES = "GST_INPUT_SERVICES"
    GST_INPUT_CAPITAL_GOODS = "GST_INPUT_CAPITAL_GOODS"
    OTHER = "OTHER"

class TransactionItem(BaseModel):
    id: str
    date: str
    counterparty: str
    counterparty_gstin: Optional[str] = None
    counterparty_pan: Optional[str] = None
    amount: float
    currency: str = "INR"
    description: str
    transaction_type: TransactionType
    candidate_category: CandidateCategory
    applicable_section: str
    tds_rate_applicable: Optional[float] = None
    itc_eligible: bool = True
    confidence: float
    requires_review: bool
    evidence_status: str = "VERIFIED"
    invoice_number: Optional[str] = None
    tags: List[str] = []

class TransactionClassificationRequest(BaseModel):
    description: str
    amount: float
    counterparty: Optional[str] = None
    counterparty_gstin: Optional[str] = None

class TransactionClassificationResult(BaseModel):
    transaction_type: str
    counterparty: str
    amount: float
    currency: str = "INR"
    description: str
    candidate_category: str
    applicable_section: str
    statutory_provision: str
    tds_deduction_required: bool
    tds_rate: float
    tds_threshold: float
    itc_eligibility: str
    confidence: float
    requires_review: bool
    legal_notes: str

class TransactionImportRequest(BaseModel):
    organisation_id: Optional[str] = "default-org"
    transactions: List[Dict[str, Any]]

class TransactionImportResponse(BaseModel):
    total_imported: int
    categorized_count: int
    requires_review_count: int
    total_amount: float
    transactions: List[TransactionItem]

class EntityResolutionMatch(BaseModel):
    counterparty_name: str
    normalized_name: str
    matched_gstin: Optional[str] = None
    pan: Optional[str] = None
    vendor_type: str
    trust_score: float
    historical_transaction_count: int
    total_volume_inr: float
    compliance_rating: str
