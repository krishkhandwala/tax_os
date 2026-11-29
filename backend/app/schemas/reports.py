from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class ReportGenerationRequest(BaseModel):
    report_type: str # "INCOME_TAX_COMPUTATION", "OLD_VS_NEW_REGIME", "GST_RECONCILIATION", "AUDIT_RISK_REPORT"
    financial_year: str = "2024-25"
    computation_id: Optional[str] = None
    reconciliation_id: Optional[str] = None
    format: str = "JSON" # "JSON", "PDF", "EXCEL"

class ReportResponse(BaseModel):
    id: str
    report_title: str
    report_type: str
    generated_at: datetime
    organisation_name: str
    pan: str
    financial_year: str
    assessment_year: str
    executive_summary: str
    report_data: Dict[str, Any]
    legal_certification_note: str
