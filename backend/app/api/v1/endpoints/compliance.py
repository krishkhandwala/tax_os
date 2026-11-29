from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.user import User
from app.models.audit import AuditFinding, ComplianceTask
from app.schemas.audit import AuditFindingResponse, ComplianceTaskResponse, AuditRunRequest
from app.services.audit.engine import run_compliance_audit, get_statutory_compliance_tasks

router = APIRouter()

@router.get("/tasks", response_model=List[ComplianceTaskResponse])
def get_compliance_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    membership = current_user.memberships[0] if current_user.memberships else None
    if not membership:
        return get_statutory_compliance_tasks("2024-25")
        
    db_tasks = db.query(ComplianceTask).filter(
        ComplianceTask.organisation_id == membership.organisation_id
    ).order_by(ComplianceTask.due_date.asc()).all()
    
    if not db_tasks:
        return get_statutory_compliance_tasks("2024-25")
    return db_tasks

@router.get("/findings", response_model=List[AuditFindingResponse])
def get_audit_findings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    membership = current_user.memberships[0] if current_user.memberships else None
    if not membership:
        return run_compliance_audit("2024-25")
        
    db_findings = db.query(AuditFinding).filter(
        AuditFinding.organisation_id == membership.organisation_id
    ).order_by(AuditFinding.created_at.desc()).all()
    
    if not db_findings:
        return run_compliance_audit("2024-25")
    return db_findings

@router.post("/evaluate", response_model=List[AuditFindingResponse])
def trigger_audit_evaluation(
    req: AuditRunRequest,
    current_user: User = Depends(get_current_user)
):
    return run_compliance_audit(financial_year=req.financial_year)
