from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class SimulationScenarioType(str, Enum):
    CAPITAL_ASSET_PURCHASE = "CAPITAL_ASSET_PURCHASE"
    TAX_REGIME_SWITCH = "TAX_REGIME_SWITCH"
    INVESTMENT_80C_80CCD = "INVESTMENT_80C_80CCD"
    CAPITAL_GAINS_HARVEST = "CAPITAL_GAINS_HARVEST"
    GST_ITC_RESTRUCTURING = "GST_ITC_RESTRUCTURING"
    SALARY_RESTRUCTURING = "SALARY_RESTRUCTURING"

class SimulationCreateRequest(BaseModel):
    title: str
    scenario_type: SimulationScenarioType
    financial_year: str = "2024-25"
    base_income: float = Field(default=2500000.0, description="Base taxable turnover or salary")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Scenario specific params")

class TaxComparisonMetric(BaseModel):
    metric_name: str
    baseline: float
    alternative: float
    difference: float = 0.0
    notes: Optional[str] = None

class SimulationLegalCondition(BaseModel):
    section: str
    condition_description: str
    is_satisfied: bool
    statutory_citation: str

class SimulationResultResponse(BaseModel):
    id: str
    title: str
    scenario_type: str
    financial_year: str
    baseline_tax_liability: float
    alternative_tax_liability: float
    tax_savings_or_liability_delta: float
    cash_flow_net_impact: float
    effective_tax_rate_baseline: float
    effective_tax_rate_alternative: float
    metrics: List[TaxComparisonMetric]
    applicable_legal_sections: List[str]
    eligibility_conditions: List[SimulationLegalCondition]
    compliance_implications: List[str]
    risk_factors: List[str]
    recommendation_summary: str
    created_at: str
