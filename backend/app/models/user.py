import uuid
from datetime import datetime
import enum
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class OrgType(str, enum.Enum):
    INDIVIDUAL = "INDIVIDUAL"
    PROPRIETORSHIP = "PROPRIETORSHIP"
    FIRM = "FIRM"
    LLP = "LLP"
    PRIVATE_LIMITED = "PRIVATE_LIMITED"
    PUBLIC_LIMITED = "PUBLIC_LIMITED"
    TRUST = "TRUST"

class MemberRole(str, enum.Enum):
    ADMIN = "ADMIN"
    CA = "CA"
    CONSULTANT = "CONSULTANT"
    REVIEWER = "REVIEWER"
    CLIENT = "CLIENT"

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    memberships = relationship("OrganisationMember", back_populates="user", cascade="all, delete-orphan")
    computations = relationship("TaxComputation", back_populates="creator")
    documents = relationship("TaxDocument", back_populates="uploader")
    research_sessions = relationship("ResearchSession", back_populates="user")

class Organisation(Base):
    __tablename__ = "organisations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    pan = Column(String(10), unique=True, index=True, nullable=False)
    gstin = Column(String(15), nullable=True, index=True)
    org_type = Column(SQLEnum(OrgType), default=OrgType.INDIVIDUAL, nullable=False)
    address = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    members = relationship("OrganisationMember", back_populates="organisation", cascade="all, delete-orphan")
    computations = relationship("TaxComputation", back_populates="organisation", cascade="all, delete-orphan")
    documents = relationship("TaxDocument", back_populates="organisation", cascade="all, delete-orphan")
    gst_invoices = relationship("GSTInvoice", back_populates="organisation", cascade="all, delete-orphan")
    audit_findings = relationship("AuditFinding", back_populates="organisation", cascade="all, delete-orphan")
    compliance_tasks = relationship("ComplianceTask", back_populates="organisation", cascade="all, delete-orphan")

class OrganisationMember(Base):
    __tablename__ = "organisation_members"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organisation_id = Column(String(36), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(SQLEnum(MemberRole), default=MemberRole.CLIENT, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    organisation = relationship("Organisation", back_populates="members")
    user = relationship("User", back_populates="memberships")
