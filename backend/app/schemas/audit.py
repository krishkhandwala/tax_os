from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict
from datetime import datetime, date

class AuditFindingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rule_code: str
    title: str
    description: str
    severity: str # "CRITICAL", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL"
    financial_year: str
    statutory_section: Optional[str] = None
    discrepancy_amount: float = 0.0
    supporting_evidence: Optional[Dict[str, Any]] = None
    remediation_protocol: Optional[str] = None
    status: str
    created_at: datetime

class ComplianceTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: Optional[str] = None
    due_date: date
    task_category: str
    statutory_form: Optional[str] = None
    status: str
    created_at: datetime

class AuditRunRequest(BaseModel):
    financial_year: str = "2024-25"
    include_cash_transactions: bool = True
    include_tds_reconciliation: bool = True
    include_gst_cross_check: bool = True
