import uuid
from datetime import datetime, date
import enum
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Enum as SQLEnum, JSON, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class GSTInvoiceSource(str, enum.Enum):
    PURCHASE_REGISTER = "PURCHASE_REGISTER"
    GSTR_2B = "GSTR_2B"
    SALES_REGISTER = "SALES_REGISTER"
    GSTR_1 = "GSTR_1"

class MatchStatus(str, enum.Enum):
    UNMATCHED = "UNMATCHED"
    MATCHED_EXACT = "MATCHED_EXACT"
    MATCHED_WITH_TOLERANCE = "MATCHED_WITH_TOLERANCE"
    VALUE_MISMATCH = "VALUE_MISMATCH"
    DATE_MISMATCH = "DATE_MISMATCH"
    INELIGIBLE_ITC = "INELIGIBLE_ITC"

class ITCEligibility(str, enum.Enum):
    ELIGIBLE = "ELIGIBLE"
    INELIGIBLE = "INELIGIBLE"
    BLOCKED_17_5 = "BLOCKED_17_5"
    RCM = "RCM"

class GSTInvoice(Base):
    __tablename__ = "gst_invoices"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organisation_id = Column(String(36), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False)
    source = Column(SQLEnum(GSTInvoiceSource), nullable=False)
    supplier_gstin = Column(String(15), index=True, nullable=False)
    supplier_name = Column(String(255), nullable=False)
    invoice_number = Column(String(50), index=True, nullable=False)
    invoice_date = Column(Date, nullable=False)
    invoice_value = Column(Numeric(15, 2), nullable=False)
    taxable_value = Column(Numeric(15, 2), nullable=False)
    igst_amount = Column(Numeric(15, 2), default=0.0)
    cgst_amount = Column(Numeric(15, 2), default=0.0)
    sgst_amount = Column(Numeric(15, 2), default=0.0)
    itc_eligibility = Column(SQLEnum(ITCEligibility), default=ITCEligibility.ELIGIBLE)
    match_status = Column(SQLEnum(MatchStatus), default=MatchStatus.UNMATCHED)
    reconciliation_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    organisation = relationship("Organisation", back_populates="gst_invoices")

class GSTReconciliation(Base):
    __tablename__ = "gst_reconciliations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organisation_id = Column(String(36), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False)
    tax_period = Column(String(20), nullable=False) # e.g. "092024" or "Q2_2024"
    total_purchase_count = Column(Numeric(10, 0), default=0)
    total_gstr2b_count = Column(Numeric(10, 0), default=0)
    matched_count = Column(Numeric(10, 0), default=0)
    mismatched_count = Column(Numeric(10, 0), default=0)
    unmatched_books_count = Column(Numeric(10, 0), default=0)
    unmatched_2b_count = Column(Numeric(10, 0), default=0)
    
    total_books_itc = Column(Numeric(15, 2), default=0.0)
    total_2b_itc = Column(Numeric(15, 2), default=0.0)
    eligible_itc_claimed = Column(Numeric(15, 2), default=0.0)
    blocked_itc_identified = Column(Numeric(15, 2), default=0.0)
    
    reconciliation_details = Column(JSON, nullable=False) # full breakdown list of pairs and status
    created_at = Column(DateTime, default=datetime.utcnow)
