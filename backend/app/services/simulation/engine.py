import uuid
from typing import Dict, List, Any
from datetime import datetime
from app.schemas.simulation import (
    SimulationCreateRequest,
    SimulationResultResponse,
    SimulationScenarioType,
    TaxComparisonMetric,
    SimulationLegalCondition
)
from app.services.computation.calculator import compute_tax as calculate_income_tax
from app.schemas.computation import IncomeTaxComputeRequest, DeductionsInput, CapitalGainsInput

SAVED_SIMULATIONS: List[Dict[str, Any]] = []

def run_counterfactual_simulation(req: SimulationCreateRequest) -> SimulationResultResponse:
    sim_id = f"SIM-{uuid.uuid4().hex[:8].upper()}"
    base_income = req.base_income
    scenario_type = req.scenario_type
    params = req.parameters
    
    metrics: List[TaxComparisonMetric] = []
    conditions: List[SimulationLegalCondition] = []
    applicable_sections: List[str] = []
    compliance_implications: List[str] = []
    risk_factors: List[str] = []
    
    if scenario_type == SimulationScenarioType.CAPITAL_ASSET_PURCHASE:
        asset_cost = float(params.get("asset_cost", 2000000.0))
        is_manufacturing = bool(params.get("is_manufacturing", True))
        days_used = int(params.get("days_used_in_fy", 200))
        
        applicable_sections = [
            "Section 32(1)(ii) - Normal Depreciation on Plant & Machinery (15%)",
            "Section 32(1)(iia) - Additional Depreciation for Manufacturing (20%)",
            "2nd Proviso to Section 32(1) - 180-day Put to Use Rule"
        ]
        
        dep_rate = 0.15
        addl_dep_rate = 0.20 if is_manufacturing else 0.0
        
        # 180 day rule: if put to use < 180 days, allow 50% of depreciation in current year
        half_rate_factor = 0.5 if days_used < 180 else 1.0
        normal_dep = asset_cost * dep_rate * half_rate_factor
        addl_dep = asset_cost * addl_dep_rate * half_rate_factor
        total_depreciation = normal_dep + addl_dep
        
        baseline_net = base_income
        alternative_net = max(0.0, base_income - total_depreciation)
        
        # Compute baseline tax
        c_base = calculate_income_tax(IncomeTaxComputeRequest(
            financial_year=req.financial_year,
            regime="NEW",
            business_profession_income=baseline_net
        ))
        
        # Compute alternative tax
        c_alt = calculate_income_tax(IncomeTaxComputeRequest(
            financial_year=req.financial_year,
            regime="NEW",
            business_profession_income=alternative_net
        ))
        
        tax_diff = c_base.total_tax_liability - c_alt.total_tax_liability
        net_cash_outflow = asset_cost - tax_diff
        
        metrics = [
            TaxComparisonMetric(metric_name="Gross Business Income", baseline=base_income, alternative=base_income),
            TaxComparisonMetric(metric_name="Allowable Depreciation (Sec 32)", baseline=0.0, alternative=total_depreciation, notes=f"Normal @ {dep_rate*100*half_rate_factor}%: ₹{normal_dep:,.0f}, Addl @ {addl_dep_rate*100*half_rate_factor}%: ₹{addl_dep:,.0f}"),
            TaxComparisonMetric(metric_name="Taxable Net Profits", baseline=baseline_net, alternative=alternative_net),
            TaxComparisonMetric(metric_name="Total Income Tax Liability", baseline=c_base.total_tax_liability, alternative=c_alt.total_tax_liability, difference=-tax_diff),
            TaxComparisonMetric(metric_name="Net First-Year Cash Impact", baseline=0.0, alternative=-net_cash_outflow, notes="Asset CapEx Outflow minus First-Year Tax Shield")
        ]
        
        conditions = [
            SimulationLegalCondition(
                section="Section 32(1)(ii)",
                condition_description="Asset must be owned wholly or partly by the assessee and used for business purposes.",
                is_satisfied=True,
                statutory_citation="Income-tax Act, 1961, s. 32(1)(ii)"
            ),
            SimulationLegalCondition(
                section="2nd Proviso to Section 32(1)",
                condition_description=f"Asset put to use for {days_used} days ({'Eligible for 100% deduction' if days_used >= 180 else 'Restricted to 50% in current year, balance in next FY'}).",
                is_satisfied=True,
                statutory_citation="Finance Act, 2015 Amendment to Sec 32(1)"
            ),
            SimulationLegalCondition(
                section="Section 32(1)(iia)",
                condition_description="Asset must be new plant & machinery installed in a manufacturing undertaking.",
                is_satisfied=is_manufacturing,
                statutory_citation="CBDT Circular No. 9/2014"
            )
        ]
        
        compliance_implications = [
            "Must maintain statutory Fixed Asset Register (FAR) under Rule 6F/Tax Audit Form 3CD Clause 18.",
            "Mandatory physical installation proof and lorry receipt (e-way bill) to verify put-to-use date.",
            "GST ITC under Section 16 CGST Act can be claimed on Capital Goods if depreciation is not claimed on tax component (Sec 16(3))."
        ]
        
        risk_factors = [
            "Claiming depreciation on capitalized GST component forfeits GST Input Tax Credit under Section 16(3) of CGST Act.",
            "Sale of asset within 3 years may trigger short-term capital gain under Section 50 upon block cessation."
        ]
        
        rec = f"Purchasing machinery worth ₹{asset_cost:,.0f} generates ₹{total_depreciation:,.0f} in first-year statutory tax shield, yielding an immediate tax savings of ₹{tax_diff:,.0f}. Net cash required after tax offset is ₹{net_cash_outflow:,.0f}."
        
        base_tax = c_base.total_tax_liability
        alt_tax = c_alt.total_tax_liability
        eff_base = (base_tax / base_income) * 100 if base_income else 0.0
        eff_alt = (alt_tax / base_income) * 100 if base_income else 0.0

    elif scenario_type == SimulationScenarioType.INVESTMENT_80C_80CCD:
        inv_80c = float(params.get("investment_80c", 150000.0))
        inv_80ccd = float(params.get("investment_80ccd_1b", 50000.0))
        inv_80d = float(params.get("investment_80d", 25000.0))
        
        applicable_sections = [
            "Section 80C - Life insurance, PPF, ELSS, PF (Cap ₹1,50,000)",
            "Section 80CCD(1B) - National Pension System Tier 1 (Cap ₹50,000)",
            "Section 80D - Health Insurance Mediclaim (Cap ₹25,000/₹50,000)",
            "Section 115BAC(1A) - Ineligibility of Chapter VI-A under New Regime"
        ]
        
        # Old regime computation
        c_base_old = calculate_income_tax(IncomeTaxComputeRequest(
            financial_year=req.financial_year,
            regime="OLD",
            salary_income=base_income
        ))
        
        c_alt_old = calculate_income_tax(IncomeTaxComputeRequest(
            financial_year=req.financial_year,
            regime="OLD",
            salary_income=base_income,
            deductions=DeductionsInput(
                section_80c=inv_80c,
                section_80ccd_1b=inv_80ccd,
                section_80d_self=inv_80d
            )
        ))
        
        total_inv = inv_80c + inv_80ccd + inv_80d
        tax_diff = c_base_old.total_tax_liability - c_alt_old.total_tax_liability
        
        metrics = [
            TaxComparisonMetric(metric_name="Gross Salary Income", baseline=base_income, alternative=base_income),
            TaxComparisonMetric(metric_name="Chapter VI-A Deductions", baseline=50000.0, alternative=50000.0 + total_inv, notes=f"80C: ₹{inv_80c:,.0f}, 80CCD(1B): ₹{inv_80ccd:,.0f}, 80D: ₹{inv_80d:,.0f}"),
            TaxComparisonMetric(metric_name="Old Regime Tax Liability", baseline=c_base_old.total_tax_liability, alternative=c_alt_old.total_tax_liability, difference=-tax_diff),
            TaxComparisonMetric(metric_name="Direct Tax Relief Yield", baseline=0.0, alternative=tax_diff, notes=f"Effective Return on Investment via Tax Savings: {(tax_diff/total_inv)*100:.1f}%")
        ]
        
        conditions = [
            SimulationLegalCondition(
                section="Section 80CCD(1B)",
                condition_description="NPS Tier-1 investment eligible exclusively beyond Section 80C limit up to ₹50,000.",
                is_satisfied=True,
                statutory_citation="Finance Act 2015 insertion"
            ),
            SimulationLegalCondition(
                section="Section 115BAC",
                condition_description="Chapter VI-A deductions (except 80CCD(2)) are forgone if opting for New Tax Regime.",
                is_satisfied=True,
                statutory_citation="Section 115BAC(2)(i)"
            )
        ]
        
        compliance_implications = [
            "Proof of investment (80C receipts, NPS PRAN statement) must be submitted to employer before Form 16 cutoff (typically Jan/Feb)."
        ]
        risk_factors = [
            "Lock-in periods apply: PPF (15 years), ELSS (3 years), NPS (until age 60)."
        ]
        
        rec = f"Deploying ₹{total_inv:,.0f} across 80C, 80CCD(1B), and 80D reduces Old Regime tax liability by ₹{tax_diff:,.0f}, offering an immediate risk-free tax shield yield of {(tax_diff/total_inv)*100:.1f}%."
        
        base_tax = c_base_old.total_tax_liability
        alt_tax = c_alt_old.total_tax_liability
        eff_base = (base_tax / base_income) * 100 if base_income else 0.0
        eff_alt = (alt_tax / base_income) * 100 if base_income else 0.0

    else:
        # Default Tax Regime Switch (OLD vs NEW)
        applicable_sections = [
            "Section 115BAC - Default Tax Regime",
            "First Schedule to Finance (No. 2) Act 2024 - Old Regime Slabs",
            "Section 87A - Tax Rebate threshold (₹7L New vs ₹5L Old)"
        ]
        
        c_old = calculate_income_tax(IncomeTaxComputeRequest(financial_year=req.financial_year, regime="OLD", salary_income=base_income))
        c_new = calculate_income_tax(IncomeTaxComputeRequest(financial_year=req.financial_year, regime="NEW", salary_income=base_income))
        
        tax_diff = c_old.total_tax_liability - c_new.total_tax_liability
        
        metrics = [
            TaxComparisonMetric(metric_name="Taxable Salary Income", baseline=base_income, alternative=base_income),
            TaxComparisonMetric(metric_name="Old Regime Liability", baseline=c_old.total_tax_liability, alternative=c_old.total_tax_liability),
            TaxComparisonMetric(metric_name="New Regime S.115BAC Liability", baseline=c_new.total_tax_liability, alternative=c_new.total_tax_liability),
            TaxComparisonMetric(metric_name="Regime Switch Advantage", baseline=0.0, alternative=abs(tax_diff), notes="Favoring New Regime" if tax_diff > 0 else "Favoring Old Regime")
        ]
        
        conditions = [
            SimulationLegalCondition(
                section="Section 115BAC(6)",
                condition_description="Salaried taxpayers can exercise regime choice each year in ITR filed under Section 139(1).",
                is_satisfied=True,
                statutory_citation="Finance Act 2023 amendment"
            )
        ]
        
        compliance_implications = [
            "Non-salaried assessees having business income must file Form 10-IEA before due date to opt out of New Regime."
        ]
        risk_factors = [
            "Business taxpayers can opt out only once in a lifetime, with one re-entry opportunity."
        ]
        
        rec = f"Under FY {req.financial_year}, the {'New Tax Regime' if tax_diff >= 0 else 'Old Tax Regime'} saves ₹{abs(tax_diff):,.0f} in net tax liability for base income of ₹{base_income:,.0f}."
        
        base_tax = c_old.total_tax_liability
        alt_tax = c_new.total_tax_liability
        eff_base = (base_tax / base_income) * 100 if base_income else 0.0
        eff_alt = (alt_tax / base_income) * 100 if base_income else 0.0

    res = SimulationResultResponse(
        id=sim_id,
        title=req.title,
        scenario_type=scenario_type.value,
        financial_year=req.financial_year,
        baseline_tax_liability=base_tax,
        alternative_tax_liability=alt_tax,
        tax_savings_or_liability_delta=tax_diff,
        cash_flow_net_impact=metrics[-1].alternative if metrics else tax_diff,
        effective_tax_rate_baseline=round(eff_base, 2),
        effective_tax_rate_alternative=round(eff_alt, 2),
        metrics=metrics,
        applicable_legal_sections=applicable_sections,
        eligibility_conditions=conditions,
        compliance_implications=compliance_implications,
        risk_factors=risk_factors,
        recommendation_summary=rec,
        created_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    )
    
    SAVED_SIMULATIONS.insert(0, res.dict())
    return res

def list_simulations() -> List[Dict[str, Any]]:
    if not SAVED_SIMULATIONS:
        # Seed default simulation
        def_req = SimulationCreateRequest(
            title="Machinery CapEx Simulation (₹20 Lakhs CNC Milling Machine)",
            scenario_type=SimulationScenarioType.CAPITAL_ASSET_PURCHASE,
            financial_year="2024-25",
            base_income=5000000.0,
            parameters={"asset_cost": 2000000.0, "is_manufacturing": True, "days_used_in_fy": 200}
        )
        run_counterfactual_simulation(def_req)
    return SAVED_SIMULATIONS
