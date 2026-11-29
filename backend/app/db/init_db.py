"""
Database Initialization & Seeding Script.
Initializes all database tables and seeds verified legal provisions,
section mappings, and default demo workspace.
"""

import sys
import os

backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from datetime import datetime, date
import uuid
from app.db.session import engine, SessionLocal, Base
from app.models import (
    User,
    Organisation,
    OrganisationMember,
    OrgType,
    MemberRole,
    LegalAct,
    LegalProvision,
    SectionMapping,
    LegalAmendment,
    VerificationStatus,
    ComplianceTask,
    AuditFinding
)
from app.core.security import get_password_hash
from app.services.legal.repository import (
    VERIFIED_LEGAL_ACTS,
    VERIFIED_PROVISIONS,
    SECTION_MAPPINGS_1961_2025
)
from app.services.audit.engine import run_compliance_audit, get_statutory_compliance_tasks

def init_db():
    print("Creating database schema...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 1. Seed Legal Acts
        for act_data in VERIFIED_LEGAL_ACTS:
            existing = db.query(LegalAct).filter(LegalAct.code == act_data["code"]).first()
            if not existing:
                act = LegalAct(
                    code=act_data["code"],
                    name=act_data["name"],
                    enactment_year=act_data["enactment_year"],
                    jurisdiction=act_data["jurisdiction"],
                    description=act_data.get("description")
                )
                db.add(act)
        db.commit()

        # 2. Seed Legal Provisions
        for prov_data in VERIFIED_PROVISIONS:
            act = db.query(LegalAct).filter(LegalAct.code == prov_data["act_code"]).first()
            if act:
                existing_prov = db.query(LegalProvision).filter(
                    LegalProvision.act_id == act.id,
                    LegalProvision.section_number == prov_data["section_number"]
                ).first()
                if not existing_prov:
                    eff_from = datetime.strptime(prov_data["effective_from"], "%Y-%m-%d").date()
                    prov = LegalProvision(
                        act_id=act.id,
                        section_number=prov_data["section_number"],
                        subsection_number=prov_data.get("subsection_number"),
                        title=prov_data["title"],
                        provision_text=prov_data["provision_text"],
                        summary=prov_data.get("summary"),
                        effective_from=eff_from,
                        applicable_financial_year=prov_data.get("applicable_financial_year", "ALL"),
                        source_url=prov_data.get("source_url"),
                        verification_status=VerificationStatus[prov_data["verification_status"]]
                    )
                    db.add(prov)
        db.commit()

        # 3. Seed Section Mappings (1961 vs 2025)
        for map_data in SECTION_MAPPINGS_1961_2025:
            existing_map = db.query(SectionMapping).filter(
                SectionMapping.legacy_section == map_data["legacy_section"]
            ).first()
            if not existing_map:
                s_map = SectionMapping(
                    legacy_act_code=map_data["legacy_act_code"],
                    legacy_section=map_data["legacy_section"],
                    new_act_code=map_data["new_act_code"],
                    new_section=map_data["new_section"],
                    subject=map_data["subject"],
                    notes=map_data.get("notes"),
                    transitional_rules=map_data.get("transitional_rules")
                )
                db.add(s_map)
        db.commit()

        # 4. Seed Demo User & Organisation
        demo_email = "ca.admin@taxos.in"
        existing_user = db.query(User).filter(User.email == demo_email).first()
        if not existing_user:
            demo_user = User(
                email=demo_email,
                hashed_password=get_password_hash("TaxOS@2025!"),
                full_name="Rajesh Sharma, FCA",
                phone="+91 98200 12345",
                is_active=True,
                is_verified=True
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
            
            demo_org = Organisation(
                name="Sharma & Associates Chartered Accountants",
                pan="AAACT1234D",
                gstin="27AAACT1234D1Z5",
                org_type=OrgType.FIRM,
                address="Nariman Point, Mumbai, Maharashtra 400021"
            )
            db.add(demo_org)
            db.commit()
            db.refresh(demo_org)
            
            membership = OrganisationMember(
                organisation_id=demo_org.id,
                user_id=demo_user.id,
                role=MemberRole.CA
            )
            db.add(membership)
            
            # Seed demo compliance tasks
            tasks = get_statutory_compliance_tasks("2024-25")
            for t in tasks:
                db_task = ComplianceTask(
                    organisation_id=demo_org.id,
                    title=t.title,
                    description=t.description,
                    due_date=t.due_date,
                    task_category=t.task_category,
                    statutory_form=t.statutory_form,
                    status=t.status
                )
                db.add(db_task)
                
            # Seed demo audit findings
            findings = run_compliance_audit("2024-25")
            for f in findings:
                db_f = AuditFinding(
                    organisation_id=demo_org.id,
                    rule_code=f.rule_code,
                    title=f.title,
                    description=f.description,
                    severity=f.severity,
                    financial_year=f.financial_year,
                    statutory_section=f.statutory_section,
                    discrepancy_amount=f.discrepancy_amount,
                    supporting_evidence=f.supporting_evidence,
                    remediation_protocol=f.remediation_protocol,
                    status=f.status
                )
                db.add(db_f)
                
            db.commit()
            print("Successfully seeded demo user, organisation, tasks, and audit findings.")

        print("Database initialization complete.")
    except Exception as e:
        db.rollback()
        print(f"Error during database initialization: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
