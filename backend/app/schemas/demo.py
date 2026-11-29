from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class DemoScenarioSummary(BaseModel):
    id: str
    title: str
    category: str
    target_persona: str
    description: str
    assessee_name: str
    pan: str
    gstin: Optional[str] = None
    annual_volume: str
    key_highlights: List[str]

class DemoScenarioDetail(BaseModel):
    scenario: DemoScenarioSummary
    tax_computation_input: Dict[str, Any]
    sample_transactions: List[Dict[str, Any]]
    gst_reconciliation_sample: List[Dict[str, Any]]
    ai_test_queries: List[str]
    what_if_simulation_input: Dict[str, Any]
