import time
from typing import Dict, List, Any, Optional
from datetime import datetime
from app.schemas.digital_twin import (
    TaxpayerProfile,
    TwinStateSummary,
    TwinTimelineEvent,
    TwinDependencyNode,
    TwinDependencyEdge,
    DigitalTwinResponse,
    RecalculationImpactResponse
)
from app.services.computation.calculator import compute_tax as calculate_income_tax
from app.schemas.computation import IncomeTaxComputeRequest

# Dynamic twin state cache
TWIN_STATE = {
    "profile": {
        "taxpayer_id": "TAX-IN-2024-8849",
        "name": "Sharma & Associates LLP",
        "pan": "AAACT1234D",
        "gstin": "27AAACT1234D1Z5",
        "taxpayer_type": "DOMESTIC_FIRM",
        "financial_year": "2024-25",
        "assessment_year": "2025-26",
        "regime": "NEW",
        "state": "Maharashtra"
    },
    "turnover": 15000000.0,
    "deductible_expenses": 6500000.0,
    "tds_credits": 450000.0,
    "tcs_credits": 30000.0,
    "advance_tax": 800000.0,
    "gst_itc_claimed": 840000.0,
    "gst_itc_reconciled": 812000.0,
    "last_sync": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
}

def get_digital_twin(taxpayer_id: str = "TAX-IN-2024-8849") -> DigitalTwinResponse:
    turnover = TWIN_STATE["turnover"]
    expenses = TWIN_STATE["deductible_expenses"]
    net_profit = turnover - expenses
    
    # Compute deterministic baseline tax
    calc_req = IncomeTaxComputeRequest(
        financial_year="2024-25",
        regime="NEW",
        business_profession_income=net_profit,
        tds_paid=TWIN_STATE["tds_credits"],
        advance_tax_paid=TWIN_STATE["advance_tax"]
    )
    comp = calculate_income_tax(calc_req)

    summary = TwinStateSummary(
        gross_turnover=turnover,
        total_deductible_expenses=expenses,
        net_taxable_income=net_profit,
        total_tax_liability=comp.total_tax_liability,
        tds_tcs_credits_available=TWIN_STATE["tds_credits"] + TWIN_STATE["tcs_credits"],
        net_tax_payable=comp.net_tax_or_refund,
        gst_itc_claimed=TWIN_STATE["gst_itc_claimed"],
        gst_itc_reconciled=TWIN_STATE["gst_itc_reconciled"],
        pending_compliance_count=2,
        open_audit_flags=1,
        twin_health_score=94.5
    )

    nodes = [
        TwinDependencyNode(id="NODE_SALES", label="Sales & Service Invoices", node_type="DATA_INPUT", value=turnover, last_updated="2024-11-20"),
        TwinDependencyNode(id="NODE_EXPENSES", label="Tax-Deductible PGBP Expenses", node_type="TAX_RULE", value=expenses, last_updated="2024-11-22"),
        TwinDependencyNode(id="NODE_NET_PGBP", label="Net Business Profits (PGBP)", node_type="DERIVED_METRIC", value=net_profit, last_updated="2024-11-25"),
        TwinDependencyNode(id="NODE_115BAC_SLAB", label="S. 115BAC Computation", node_type="LEGAL_PROVISION", value=comp.total_tax_liability, last_updated="2024-11-25"),
        TwinDependencyNode(id="NODE_TDS_CREDIT", label="Form 26AS TDS Credits", node_type="EVIDENCE_VERIFIED", value=TWIN_STATE["tds_credits"], last_updated="2024-11-24"),
        TwinDependencyNode(id="NODE_NET_PAYABLE", label="Net Tax Payable / Refund", node_type="FINAL_LIABILITY", value=comp.net_tax_or_refund, last_updated="2024-11-25")
    ]

    edges = [
        TwinDependencyEdge(source="NODE_SALES", target="NODE_NET_PGBP", relationship="AGGREGATES_INTO", formula_or_section="Section 28(i)"),
        TwinDependencyEdge(source="NODE_EXPENSES", target="NODE_NET_PGBP", relationship="DEDUCTED_FROM", formula_or_section="Section 30 to 37(1)"),
        TwinDependencyEdge(source="NODE_NET_PGBP", target="NODE_115BAC_SLAB", relationship="TAXED_UNDER", formula_or_section="Section 115BAC(1A)"),
        TwinDependencyEdge(source="NODE_TDS_CREDIT", target="NODE_NET_PAYABLE", relationship="OFFSET_AGAINST", formula_or_section="Section 199 r.w. Rule 37BA"),
        TwinDependencyEdge(source="NODE_115BAC_SLAB", target="NODE_NET_PAYABLE", relationship="NET_SETTLEMENT", formula_or_section="Section 140A / 143(1)")
    ]

    timeline = [
        TwinTimelineEvent(
            event_id="EV-101",
            timestamp="2024-11-20 10:14:00",
            event_type="TRANSACTION_IMPORTED",
            description="Imported Q2 Client Billing: ₹45,00,000",
            amount=4500000.0,
            affected_sections=["Section 28(i)", "GSTR-1 Table 4A"],
            impact_delta_tax=1350000.0,
            status="APPLIED"
        ),
        TwinTimelineEvent(
            event_id="EV-102",
            timestamp="2024-11-22 14:30:00",
            event_type="EXPENSE_VALIDATED",
            description="Verified Section 194J Legal Retainer invoice: ₹3,50,000 with 10% TDS deposit",
            amount=350000.0,
            affected_sections=["Section 37(1)", "Section 40(a)(ia)", "Section 194J"],
            impact_delta_tax=-105000.0,
            status="APPLIED"
        ),
        TwinTimelineEvent(
            event_id="EV-103",
            timestamp="2024-11-24 16:45:00",
            event_type="DOCUMENT_MATCHED",
            description="Form 26AS Part A matched 14 TDS certificates for FY 2024-25",
            amount=450000.0,
            affected_sections=["Section 199", "Rule 37BA"],
            impact_delta_tax=-450000.0,
            status="APPLIED"
        )
    ]

    risks = [
        {
            "id": "RISK-01",
            "section": "Section 16(2)(aa) CGST Act",
            "severity": "MEDIUM",
            "title": "GSTR-2B Mismatch Discrepancy",
            "description": "₹28,000 ITC claimed in purchase register not reflected in GSTR-2B for period Sep 2024."
        },
        {
            "id": "RISK-02",
            "section": "Section 43B(h) Income Tax Act",
            "severity": "LOW",
            "title": "MSME 45-Day Payment Screening",
            "description": "3 vendor invoices totaling ₹1,42,000 require payment within 45 days to prevent year-end disallowance."
        }
    ]

    return DigitalTwinResponse(
        profile=TaxpayerProfile(**TWIN_STATE["profile"]),
        summary=summary,
        nodes=nodes,
        edges=edges,
        timeline=timeline,
        compliance_risks=risks,
        last_synced_at=TWIN_STATE["last_sync"]
    )

def recalculate_digital_twin_node(modified_node_id: str, new_value: float) -> RecalculationImpactResponse:
    """Selective reactive recalculation for the digital twin dependency graph."""
    start_time = time.time()
    invalidated = []
    
    old_expenses = TWIN_STATE["deductible_expenses"]
    old_turnover = TWIN_STATE["turnover"]
    
    if modified_node_id == "NODE_EXPENSES":
        TWIN_STATE["deductible_expenses"] = new_value
        invalidated = ["NODE_NET_PGBP", "NODE_115BAC_SLAB", "NODE_NET_PAYABLE"]
    elif modified_node_id == "NODE_SALES":
        TWIN_STATE["turnover"] = new_value
        invalidated = ["NODE_NET_PGBP", "NODE_115BAC_SLAB", "NODE_NET_PAYABLE"]
    elif modified_node_id == "NODE_TDS_CREDIT":
        TWIN_STATE["tds_credits"] = new_value
        invalidated = ["NODE_NET_PAYABLE"]
    else:
        invalidated = ["NODE_NET_PAYABLE"]

    TWIN_STATE["last_sync"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    # Compute differential
    old_net = old_turnover - old_expenses
    new_net = TWIN_STATE["turnover"] - TWIN_STATE["deductible_expenses"]
    
    c_old = calculate_income_tax(IncomeTaxComputeRequest(financial_year="2024-25", regime="NEW", business_profession_income=old_net))
    c_new = calculate_income_tax(IncomeTaxComputeRequest(financial_year="2024-25", regime="NEW", business_profession_income=new_net))
    
    diff = c_new.total_tax_liability - c_old.total_tax_liability
    elapsed = (time.time() - start_time) * 1000.0

    return RecalculationImpactResponse(
        modified_node=modified_node_id,
        downstream_nodes_invalidated=invalidated,
        recalculated_tax_liability=c_new.total_tax_liability,
        tax_difference=diff,
        cashflow_impact=-diff,
        recalculation_time_ms=round(elapsed, 2)
    )
