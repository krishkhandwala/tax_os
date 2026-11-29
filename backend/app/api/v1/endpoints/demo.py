from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.schemas.demo import DemoScenarioSummary, DemoScenarioDetail
from app.services.demo.scenarios import (
    get_demo_scenarios_list,
    get_demo_scenario_by_id,
    DEMO_SCENARIOS_DATA
)
from app.services.digital_twin.engine import TWIN_STATE
from app.services.transactions.intelligence import MOCK_TRANSACTIONS_DB
from app.schemas.transactions import TransactionItem, TransactionType, CandidateCategory

router = APIRouter()

@router.get("/scenarios", response_model=List[DemoScenarioSummary])
def list_demo_scenarios():
    """Retrieve pre-built realistic testing scenarios for CAs, businesses, and individuals."""
    return get_demo_scenarios_list()

@router.get("/scenarios/{scenario_id}", response_model=DemoScenarioDetail)
def get_demo_scenario(scenario_id: str):
    """Retrieve complete test payload including transactions, computation inputs, and AI queries."""
    if scenario_id not in DEMO_SCENARIOS_DATA:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return get_demo_scenario_by_id(scenario_id)

@router.post("/load/{scenario_id}")
def load_scenario_into_twin(scenario_id: str):
    """Load the chosen scenario into the live Digital Twin and transaction register with 1 click."""
    scenario = get_demo_scenario_by_id(scenario_id)
    
    # Update active digital twin state
    TWIN_STATE["profile"]["name"] = scenario.scenario.assessee_name
    TWIN_STATE["profile"]["pan"] = scenario.scenario.pan
    TWIN_STATE["profile"]["gstin"] = scenario.scenario.gstin or "N/A"
    
    comp_in = scenario.tax_computation_input
    biz_inc = comp_in.get("business_profession_income", 0.0)
    salary = comp_in.get("salary_income", 0.0)
    
    total_rev = biz_inc if biz_inc > 0 else salary
    TWIN_STATE["turnover"] = total_rev * 1.5 if biz_inc > 0 else salary
    TWIN_STATE["deductible_expenses"] = TWIN_STATE["turnover"] - total_rev
    TWIN_STATE["tds_credits"] = comp_in.get("tds_paid", 0.0)
    TWIN_STATE["advance_tax"] = comp_in.get("advance_tax_paid", 0.0)
    
    # Inject sample transactions if available
    if scenario.sample_transactions:
        for t in scenario.sample_transactions:
            MOCK_TRANSACTIONS_DB.insert(0, {
                "id": t["id"],
                "date": t["date"],
                "counterparty": t["counterparty"],
                "counterparty_gstin": scenario.scenario.gstin,
                "counterparty_pan": scenario.scenario.pan,
                "amount": t["amount"],
                "currency": "INR",
                "description": t["description"],
                "transaction_type": TransactionType.EXPENSE if "SALES" not in t.get("category", "") else TransactionType.INCOME,
                "candidate_category": getattr(CandidateCategory, t.get("category", "OTHER"), CandidateCategory.OTHER),
                "applicable_section": t.get("section", "Section 37(1)"),
                "tds_rate_applicable": t.get("tds_rate", 0.0),
                "itc_eligible": t.get("itc_eligible", True),
                "confidence": 0.98,
                "requires_review": False,
                "evidence_status": "VERIFIED",
                "invoice_number": f"INV-{t['id']}",
                "tags": [scenario_id, t.get("category", "")]
            })
            
    return {
        "status": "SUCCESS",
        "message": f"Successfully loaded scenario '{scenario.scenario.title}' into live Digital Twin.",
        "active_assessee": scenario.scenario.assessee_name,
        "pan": scenario.scenario.pan,
        "turnover": TWIN_STATE["turnover"],
        "tds_credits": TWIN_STATE["tds_credits"]
    }
