from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.user import User
from app.schemas.legal import (
    ResearchQueryRequest,
    ResearchQueryResponse,
    LegalProvisionResponse,
    SectionMappingResponse
)
from app.services.legal.search import answer_research_query, find_provisions
from app.services.legal.repository import VERIFIED_PROVISIONS, SECTION_MAPPINGS_1961_2025

router = APIRouter()

@router.post("/query", response_model=ResearchQueryResponse)
def submit_research_query(
    req: ResearchQueryRequest,
    current_user: User = Depends(get_current_user)
):
    return answer_research_query(req)

@router.get("/provisions")
def list_provisions(
    act_code: Optional[str] = Query(None, description="e.g. ITA_1961, ITA_2025, CGST_2017"),
    section: Optional[str] = Query(None, description="e.g. 115BAC, 112A, 16"),
    query: Optional[str] = Query(None, description="keyword search")
):
    results = find_provisions(section_number=section, act_code=act_code, query_text=query)
    # Format provisions with simulated IDs if coming directly from repository
    return [
        {
            "id": f"prov_{p['act_code']}_{p['section_number']}",
            "act_code": p["act_code"],
            "section_number": p["section_number"],
            "subsection_number": p.get("subsection_number"),
            "title": p["title"],
            "provision_text": p["provision_text"],
            "summary": p.get("summary"),
            "effective_from": p["effective_from"],
            "applicable_financial_year": p.get("applicable_financial_year", "ALL"),
            "source_url": p.get("source_url"),
            "verification_status": p["verification_status"]
        }
        for p in results
    ]

@router.get("/section-mappings")
def list_section_mappings():
    return [
        {
            "id": f"map_{m['legacy_section']}",
            "legacy_act_code": m["legacy_act_code"],
            "legacy_section": m["legacy_section"],
            "new_act_code": m["new_act_code"],
            "new_section": m["new_section"],
            "subject": m["subject"],
            "notes": m.get("notes"),
            "transitional_rules": m.get("transitional_rules")
        }
        for m in SECTION_MAPPINGS_1961_2025
    ]
