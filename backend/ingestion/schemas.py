"""
TaxOS Statutory Document Ingestion Schemas
Defines structured metadata, document types, and section representations with 100% source traceability.
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl
from datetime import date


class DocumentType(str, Enum):
    BARE_ACT = "Bare Act"
    RULES = "Rules"
    FINANCE_ACT = "Finance Act"
    NOTIFICATION = "Notification"
    CIRCULAR = "Circular"
    JUDGMENT = "Judgment"
    ORDER = "Order"
    GUIDANCE_DOCUMENT = "Guidance document"


class TaxDomain(str, Enum):
    INCOME_TAX = "Income Tax"
    GST = "GST"
    TDS_TCS = "TDS / TCS"
    CORPORATE_TAX = "Corporate Tax"
    INTERNATIONAL_TAX = "International Tax"
    CUSTOMS = "Customs"


class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PENDING_REVIEW = "PENDING_REVIEW"
    DRAFT = "DRAFT"


class ExtractedClause(BaseModel):
    clause_id: str
    clause_label: str  # e.g., "(a)", "(h)", "(ia)"
    text: str
    effective_from: Optional[str] = None


class ExtractedSubsection(BaseModel):
    subsection_id: str
    subsection_number: str  # e.g., "(1)", "(2)"
    text: str
    clauses: List[ExtractedClause] = Field(default_factory=list)
    provisos: List[str] = Field(default_factory=list)
    explanations: List[str] = Field(default_factory=list)


class ExtractedSection(BaseModel):
    section_id: str  # e.g. "SEC_115BAC", "SEC_43B"
    act_code: str  # e.g. "ITA_1961", "CGST_2017", "ITA_2025"
    section_number: str  # e.g. "115BAC", "43B", "16"
    title: str
    full_text: str
    subsections: List[ExtractedSubsection] = Field(default_factory=list)
    page_start: int = 1
    page_end: int = 1
    effective_from: str  # YYYY-MM-DD
    amended_by: Optional[str] = None  # e.g. "Finance (No. 2) Act, 2024"
    source_doc_id: str
    source_hash: str


class DocumentMetadata(BaseModel):
    document_id: str = Field(..., description="Unique alphanumeric identifier e.g. DOC-ITA1961-FA2024")
    title: str = Field(..., description="Official title of the statutory document")
    authority: str = Field(..., description="Issuing authority e.g. Parliament of India, CBDT, CBIC, Supreme Court")
    jurisdiction: str = Field(default="India")
    tax_domain: TaxDomain
    document_type: DocumentType
    law_version: str = Field(..., description="E.g. Finance (No. 2) Act, 2024 / AY 2025-26")
    publication_date: str = Field(..., description="Date of official gazette notification (YYYY-MM-DD)")
    effective_date: str = Field(..., description="Date of statutory enforceability (YYYY-MM-DD)")
    expiry_date: Optional[str] = Field(default=None, description="Date of repeal or sunset, if applicable")
    official_source_url: str = Field(..., description="Official portal URL")
    retrieval_date: str = Field(..., description="Date when document was retrieved (YYYY-MM-DD)")
    page_count: int = Field(default=1, ge=1)
    sha256_hash: str = Field(..., description="Hexadecimal SHA-256 hash of document binary/text")
    verification_status: VerificationStatus = Field(default=VerificationStatus.VERIFIED)
    notes: Optional[str] = None


class IngestedDocument(BaseModel):
    metadata: DocumentMetadata
    raw_text: str
    sections: List[ExtractedSection] = Field(default_factory=list)
    extraction_warnings: List[str] = Field(default_factory=list)
