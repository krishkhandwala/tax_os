from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.user import User
from app.schemas.reports import ReportGenerationRequest, ReportResponse
from app.services.reports.generator import generate_compliance_report

router = APIRouter()

@router.post("/generate", response_model=ReportResponse)
def create_report(
    req: ReportGenerationRequest,
    current_user: User = Depends(get_current_user)
):
    org_name = "Sharma & Associates Client"
    pan = "AAACT1234D"
    if current_user.memberships:
        org = current_user.memberships[0].organisation
        org_name = org.name
        pan = org.pan
    return generate_compliance_report(req, org_name=org_name, pan=pan)
