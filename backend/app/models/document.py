import uuid
from datetime import datetime
import enum
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Enum as SQLEnum, JSON, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class DocType(str, enum.Enum):
    FORM_16 = "FORM_16"
    FORM_26AS = "FORM_26AS"
    AIS = "AIS"
    TIS = "TIS"
    SALARY_SLIP = "SALARY_SLIP"
    BANK_STATEMENT = "BANK_STATEMENT"
    CAPITAL_GAINS_STATEMENT = "CAPITAL_GAINS_STATEMENT"
    GST_INVOICE = "GST_INVOICE"
    TAX_NOTICE = "TAX_NOTICE"
    OTHER = "OTHER"

class ExtractionStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    EXTRACTED = "EXTRACTED"
    FAILED = "FAILED"
    VERIFIED = "VERIFIED"

class TaxDocument(Base):
    __tablename__ = "tax_documents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organisation_id = Column(String(36), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False)
    uploaded_by = Column(String(36), ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    mime_type = Column(String(100), default="application/pdf")
    file_size_bytes = Column(Integer, default=0)
    checksum_sha256 = Column(String(64), nullable=False, index=True)
    doc_type = Column(SQLEnum(DocType), default=DocType.FORM_16)
    financial_year = Column(String(20), default="2024-25")
    extraction_status = Column(SQLEnum(ExtractionStatus), default=ExtractionStatus.PENDING)
    confidence_score = Column(Float, default=0.0)
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    organisation = relationship("Organisation", back_populates="documents")
    uploader = relationship("User", back_populates="documents")
    extracted_fields = relationship("ExtractedField", back_populates="document", cascade="all, delete-orphan")

class ExtractedField(Base):
    __tablename__ = "extracted_fields"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String(36), ForeignKey("tax_documents.id", ondelete="CASCADE"), nullable=False)
    field_key = Column(String(100), nullable=False) # e.g. "gross_salary", "tds_deducted", "employer_tan"
    field_value = Column(String(500), nullable=False)
    raw_text = Column(Text, nullable=True)
    confidence = Column(Float, default=1.0)
    page_number = Column(Integer, default=1)
    bounding_box = Column(JSON, nullable=True) # {"x": 10, "y": 20, "w": 100, "h": 30}
    is_verified_by_user = Column(Boolean, default=False)
    verified_value = Column(String(500), nullable=True)

    # Relationships
    document = relationship("TaxDocument", back_populates="extracted_fields")
