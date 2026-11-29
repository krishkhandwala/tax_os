from typing import Optional, List, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel, Field

class TaxpayerProfile(BaseModel):
    taxpayer_id: str
    name: str
    pan: str
    gstin: Optional[str] = None
    taxpayer_type: str = "COMPANY"
    financial_year: str = "2024-25"
    assessment_year: str = "2025-26"
    regime: str = "NEW"
    state: str = "Maharashtra"

class TwinStateSummary(BaseModel):
    gross_turnover: float
    total_deductible_expenses: float
    net_taxable_income: float
    total_tax_liability: float
    tds_tcs_credits_available: float
    net_tax_payable: float
    gst_itc_claimed: float
    gst_itc_reconciled: float
    pending_compliance_count: int
    open_audit_flags: int
    twin_health_score: float

class TwinTimelineEvent(BaseModel):
    event_id: str
    timestamp: str
    event_type: str
    description: str
    amount: Optional[float] = None
    affected_sections: List[str] = []
    impact_delta_tax: float = 0.0
    status: str = "APPLIED"

class TwinDependencyNode(BaseModel):
    id: str
    label: str
    node_type: str
    value: Any
    is_stale: bool = False
    last_updated: str

class TwinDependencyEdge(BaseModel):
    source: str
    target: str
    relationship: str
    formula_or_section: str

class DigitalTwinResponse(BaseModel):
    profile: TaxpayerProfile
    summary: TwinStateSummary
    nodes: List[TwinDependencyNode]
    edges: List[TwinDependencyEdge]
    timeline: List[TwinTimelineEvent]
    compliance_risks: List[Dict[str, Any]]
    last_synced_at: str

class RecalculationTriggerRequest(BaseModel):
    taxpayer_id: str
    modified_node_id: str
    new_value: float

class RecalculationImpactResponse(BaseModel):
    modified_node: str
    downstream_nodes_invalidated: List[str]
    recalculated_tax_liability: float
    tax_difference: float
    cashflow_impact: float
    recalculation_time_ms: float
