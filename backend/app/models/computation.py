import uuid
from datetime import datetime
import enum
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey, Enum as SQLEnum, JSON, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class TaxRegime(str, enum.Enum):
    OLD = "OLD"
    NEW = "NEW"

class TaxComputation(Base):
    __tablename__ = "tax_computations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organisation_id = Column(String(36), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False)
    created_by_user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    financial_year = Column(String(20), nullable=False) # e.g. "2024-25"
    assessment_year = Column(String(20), nullable=False) # e.g. "2025-26"
    selected_regime = Column(SQLEnum(TaxRegime), nullable=False)
    
    # Financial aggregate values
    gross_total_income = Column(Numeric(15, 2), default=0.0)
    total_deductions = Column(Numeric(15, 2), default=0.0)
    taxable_income = Column(Numeric(15, 2), default=0.0)
    base_tax_liability = Column(Numeric(15, 2), default=0.0)
    rebate_87a = Column(Numeric(15, 2), default=0.0)
    tax_after_rebate = Column(Numeric(15, 2), default=0.0)
    surcharge = Column(Numeric(15, 2), default=0.0)
    marginal_relief = Column(Numeric(15, 2), default=0.0)
    health_and_education_cess = Column(Numeric(15, 2), default=0.0)
    total_tax_liability = Column(Numeric(15, 2), default=0.0)
    prepaid_taxes = Column(Numeric(15, 2), default=0.0) # TDS + TCS + Advance Tax
    net_tax_or_refund = Column(Numeric(15, 2), default=0.0)
    
    # Full breakdown JSON tree
    computation_breakdown = Column(JSON, nullable=False)
    statutory_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    organisation = relationship("Organisation", back_populates="computations")
    creator = relationship("User", back_populates="computations")
    line_items = relationship("CalculationLineItem", back_populates="computation", cascade="all, delete-orphan")

class CalculationLineItem(Base):
    __tablename__ = "calculation_line_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    computation_id = Column(String(36), ForeignKey("tax_computations.id", ondelete="CASCADE"), nullable=False)
    category = Column(String(100), nullable=False) # e.g., "SALARY_STANDARD_DEDUCTION", "SECTION_80C", "STCG_111A"
    head_of_income = Column(String(50), nullable=False) # "SALARY", "HOUSE_PROPERTY", "CAPITAL_GAINS", etc.
    amount = Column(Numeric(15, 2), nullable=False)
    legal_section = Column(String(50), nullable=True) # e.g., "Sec 16(ia)", "Sec 80C", "Sec 111A"
    calculation_rule_applied = Column(Text, nullable=True)

    # Relationships
    computation = relationship("TaxComputation", back_populates="line_items")

class TaxRuleVersion(Base):
    __tablename__ = "tax_rule_versions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    financial_year = Column(String(20), unique=True, index=True, nullable=False)
    assessment_year = Column(String(20), nullable=False)
    governing_act = Column(String(100), default="Income-tax Act, 1961 as amended by Finance Act 2024")
    rules_payload = Column(JSON, nullable=False) # Serialized slabs, rates, thresholds
    is_active = Column(SQLEnum(TaxRegime), default=TaxRegime.NEW)
    created_at = Column(DateTime, default=datetime.utcnow)
