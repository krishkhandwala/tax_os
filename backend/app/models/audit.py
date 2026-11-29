import uuid
from datetime import datetime, date
import enum
from sqlalchemy import Column, String, Numeric, Date, DateTime, ForeignKey, Enum as SQLEnum, JSON, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class SeverityLevel(str, enum.Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFORMATIONAL = "INFORMATIONAL"

class FindingStatus(str, enum.Enum):
    OPEN = "OPEN"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"

class TaskStatus(str, enum.Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    OVERDUE = "OVERDUE"

class AuditFinding(Base):
    __tablename__ = "audit_findings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organisation_id = Column(String(36), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False)
    rule_code = Column(String(50), nullable=False) # e.g. "RULE_269SS_CASH", "RULE_80C_EXCESS", "RULE_TDS_MISMATCH"
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(SQLEnum(SeverityLevel), default=SeverityLevel.MEDIUM)
    financial_year = Column(String(20), nullable=False)
    statutory_section = Column(String(50), nullable=True) # e.g. "Sec 269SS", "Sec 194A", "Sec 80C"
    discrepancy_amount = Column(Numeric(15, 2), default=0.0)
    supporting_evidence = Column(JSON, nullable=True)
    remediation_protocol = Column(Text, nullable=True)
    status = Column(SQLEnum(FindingStatus), default=FindingStatus.OPEN)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    organisation = relationship("Organisation", back_populates="audit_findings")

class ComplianceTask(Base):
    __tablename__ = "compliance_tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organisation_id = Column(String(36), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(Date, nullable=False)
    task_category = Column(String(50), default="INCOME_TAX") # "INCOME_TAX", "GST", "ADVANCE_TAX", "TDS"
    statutory_form = Column(String(50), nullable=True) # "ITR-1", "ITR-2", "GSTR-1", "GSTR-3B", "Form 26Q"
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    organisation = relationship("Organisation", back_populates="compliance_tasks")
