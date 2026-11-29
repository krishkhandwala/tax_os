from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import date

class AmendmentItem(BaseModel):
    id: str
    section_number: str
    act_name: str
    amending_act: str # e.g. "Finance (No. 2) Act, 2024"
    nature: str
    pre_amendment_summary: str
    post_amendment_summary: str
    effective_date: str
    impact_level: str # "HIGH", "MEDIUM", "LOW"
    operational_impact: str
    circular_reference: Optional[str] = None

class AmendmentTimelineResponse(BaseModel):
    total_amendments: int
    tracked_fiscal_years: List[str]
    amendments: List[AmendmentItem]
