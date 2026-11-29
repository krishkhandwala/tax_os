import uuid
from datetime import datetime, date
import enum
from sqlalchemy import Column, String, Integer, Text, Date, DateTime, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from app.db.session import Base

class VerificationStatus(str, enum.Enum):
    VERIFIED_GAZETTE = "VERIFIED_GAZETTE"
    CIRCULAR_BACKED = "CIRCULAR_BACKED"
    PENDING_REVIEW = "PENDING_REVIEW"

class AmendmentType(str, enum.Enum):
    INSERTION = "INSERTION"
    SUBSTITUTION = "SUBSTITUTION"
    OMISSION = "OMISSION"
    MODIFICATION = "MODIFICATION"

class LegalAct(Base):
    __tablename__ = "legal_acts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(50), unique=True, index=True, nullable=False) # e.g. "ITA_1961", "ITA_2025", "CGST_2017"
    name = Column(String(255), nullable=False)
    jurisdiction = Column(String(50), default="India")
    enactment_year = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)

    # Relationships
    provisions = relationship("LegalProvision", back_populates="act", cascade="all, delete-orphan")

class LegalProvision(Base):
    __tablename__ = "legal_provisions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    act_id = Column(String(36), ForeignKey("legal_acts.id", ondelete="CASCADE"), nullable=False)
    section_number = Column(String(50), index=True, nullable=False) # e.g. "115BAC", "80C", "112A"
    subsection_number = Column(String(50), nullable=True)
    clause_number = Column(String(50), nullable=True)
    title = Column(String(255), nullable=False)
    provision_text = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    effective_from = Column(Date, nullable=False)
    effective_until = Column(Date, nullable=True)
    applicable_financial_year = Column(String(20), default="ALL")
    source_url = Column(String(500), nullable=True)
    verification_status = Column(SQLEnum(VerificationStatus), default=VerificationStatus.VERIFIED_GAZETTE)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    act = relationship("LegalAct", back_populates="provisions")
    amendments = relationship("LegalAmendment", back_populates="provision", cascade="all, delete-orphan")

class SectionMapping(Base):
    __tablename__ = "section_mappings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    legacy_act_code = Column(String(50), default="ITA_1961")
    legacy_section = Column(String(50), index=True, nullable=False)
    new_act_code = Column(String(50), default="ITA_2025")
    new_section = Column(String(50), index=True, nullable=False)
    subject = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    transitional_rules = Column(Text, nullable=True)

class LegalAmendment(Base):
    __tablename__ = "legal_amendments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    provision_id = Column(String(36), ForeignKey("legal_provisions.id", ondelete="CASCADE"), nullable=False)
    amending_act = Column(String(255), nullable=False) # e.g. "Finance (No. 2) Act, 2024"
    nature_of_amendment = Column(SQLEnum(AmendmentType), default=AmendmentType.SUBSTITUTION)
    pre_amendment_text = Column(Text, nullable=True)
    post_amendment_text = Column(Text, nullable=False)
    effective_date = Column(Date, nullable=False)
    circular_reference = Column(String(255), nullable=True)
    summary_impact = Column(Text, nullable=True)

    # Relationships
    provision = relationship("LegalProvision", back_populates="amendments")
