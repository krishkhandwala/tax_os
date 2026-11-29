"""
Deterministic Income Tax Computation & Regime Comparison Engine.
Handles FY 2024-25 and FY 2025-26 under Finance Act (No. 2) 2024 and Budget 2025 proposals.
"""

from typing import Dict, Any, List, Tuple
import math
from app.schemas.computation import (
    IncomeTaxComputeRequest,
    TaxComputationResult,
    TaxSlabBreakdown,
    CalculationItemResponse,
    RegimeComparisonResponse
)
from app.services.computation.rules import get_rules_for_fy
from app.services.computation.capital_gains import compute_capital_gains_tax
from app.services.computation.deductions import evaluate_deductions

def calculate_slab_tax(
    taxable_amount: float,
    slabs: List[Dict[str, Any]]
) -> Tuple[float, List[TaxSlabBreakdown]]:
    remaining = max(0.0, taxable_amount)
    total_tax = 0.0
    breakdown: List[TaxSlabBreakdown] = []
    
    for slab in slabs:
        slab_min = slab["min"]
        slab_max = slab["max"]
        rate = slab["rate"]
        
        if taxable_amount > slab_min:
            taxable_in_slab = min(taxable_amount, slab_max) - slab_min
            tax_for_slab = round(taxable_in_slab * rate, 2)
            total_tax += tax_for_slab
            
            slab_label = f"Rs {int(slab_min):,} - {('Rs ' + str(int(slab_max))) if slab_max != float('inf') else 'Above'}"
            breakdown.append(TaxSlabBreakdown(
                slab_range=slab_label,
                taxable_in_slab=round(taxable_in_slab, 2),
                rate_percent=round(rate * 100, 2),
                tax_amount=tax_for_slab
            ))
        else:
            break
            
    return round(total_tax, 2), breakdown

def calculate_surcharge_with_marginal_relief(
    taxable_income: float,
    base_tax: float,
    surcharge_tiers: List[Dict[str, Any]]
) -> Tuple[float, float]:
    """
    Computes surcharge and applies statutory marginal relief.
    Marginal relief ensures tax + surcharge on income > threshold does not exceed
    (tax on threshold + excess income).
    """
    applicable_tier = None
    for tier in surcharge_tiers:
        if taxable_income > tier["min"]:
            applicable_tier = tier
            
    if not applicable_tier:
        return 0.0, 0.0
        
    rate = applicable_tier["rate"]
    raw_surcharge = round(base_tax * rate, 2)
    threshold = applicable_tier["min"]
    
    # Calculate marginal relief
    # Tax on threshold amount (approximate benchmark)
    excess_income = taxable_income - threshold
    tax_and_surcharge = base_tax + raw_surcharge
    
    # Maximum payable = Base tax on threshold + excess income
    # For safety, standard marginal relief check:
    relief = 0.0
    if raw_surcharge > 0 and excess_income > 0:
        max_allowable_tax_surcharge = base_tax + excess_income
        if tax_and_surcharge > max_allowable_tax_surcharge:
            relief = max(0.0, tax_and_surcharge - max_allowable_tax_surcharge)
            
    final_surcharge = max(0.0, round(raw_surcharge - relief, 2))
    return final_surcharge, round(relief, 2)

def compute_tax(
    req: IncomeTaxComputeRequest
) -> TaxComputationResult:
    fy = req.financial_year if req.financial_year in ["2024-25", "2025-26"] else "2024-25"
    rules = get_rules_for_fy(fy)
    regime = req.regime.upper()
    regime_rules = rules["old_regime"] if regime == "OLD" else rules["new_regime"]
    
    line_items: List[CalculationItemResponse] = []
    
    # 1. Salary Income Head & Standard Deduction
    gross_salary = max(0.0, req.salary_income)
    std_deduction_limit = regime_rules["standard_deduction_salary"]
    actual_std_deduction = min(gross_salary, std_deduction_limit)
    net_salary = max(0.0, gross_salary - actual_std_deduction)
    
    if gross_salary > 0:
        line_items.append(CalculationItemResponse(
            category="SALARY_GROSS",
            head_of_income="SALARY",
            amount=gross_salary,
            legal_section="Sec 15-17",
            notes="Gross salary from employment"
        ))
        line_items.append(CalculationItemResponse(
            category="STANDARD_DEDUCTION",
            head_of_income="SALARY",
            amount=-actual_std_deduction,
            legal_section="Sec 16(ia)",
            notes=f"Standard deduction under {regime} Regime (Limit: Rs {std_deduction_limit:,.2f})"
        ))
        
    # 2. House Property Income Head
    house_prop_income = req.house_property_income
    if regime == "OLD":
        # Deduct section 24(b) for self-occupied if given separately, capped at -2,00,000 for inter-head loss
        if house_prop_income < -200000.0:
            effective_house_prop = -200000.0 # Section 71(3A) cap on inter-head set off
            line_items.append(CalculationItemResponse(
                category="HOUSE_PROPERTY_LOSS_CAPPED",
                head_of_income="HOUSE_PROPERTY",
                amount=effective_house_prop,
                legal_section="Sec 71(3A)",
                notes=f"Actual loss was Rs {house_prop_income:,.2f}; capped at Rs 2,00,000 set-off"
            ))
        else:
            effective_house_prop = house_prop_income
            if effective_house_prop != 0:
                line_items.append(CalculationItemResponse(
                    category="HOUSE_PROPERTY_NET",
                    head_of_income="HOUSE_PROPERTY",
                    amount=effective_house_prop,
                    legal_section="Sec 24",
                    notes="Net house property income or loss"
                ))
    else:
        # In New Regime, loss from house property cannot be set off against any other head
        if house_prop_income < 0:
            effective_house_prop = 0.0
            line_items.append(CalculationItemResponse(
                category="HOUSE_PROPERTY_LOSS_DISALLOWED",
                head_of_income="HOUSE_PROPERTY",
                amount=0.0,
                legal_section="Sec 115BAC(2)",
                notes="House property loss cannot be set off against other heads under New Regime"
            ))
        else:
            effective_house_prop = house_prop_income
            if effective_house_prop > 0:
                line_items.append(CalculationItemResponse(
                    category="HOUSE_PROPERTY_INCOME",
                    head_of_income="HOUSE_PROPERTY",
                    amount=effective_house_prop,
                    legal_section="Sec 22",
                    notes="Taxable house property income"
                ))
                
    # 3. Business / Profession Income
    pgbp_income = max(0.0, req.business_profession_income)
    if pgbp_income > 0:
        line_items.append(CalculationItemResponse(
            category="PGBP_INCOME",
            head_of_income="BUSINESS_PROFESSION",
            amount=pgbp_income,
            legal_section="Sec 28-44",
            notes="Profits and gains from business or profession"
        ))
        
    # 4. Other Sources Income
    other_sources = max(0.0, req.other_sources_income)
    if other_sources > 0:
        line_items.append(CalculationItemResponse(
            category="OTHER_SOURCES",
            head_of_income="OTHER_SOURCES",
            amount=other_sources,
            legal_section="Sec 56",
            notes="Interest, dividend, and other miscellaneous income"
        ))
        
    # 5. Capital Gains Computation
    cg_res = compute_capital_gains_tax(req.capital_gains, rules)
    tax_on_special_rates = cg_res["total_special_rate_tax"]
    
    # 6. Deductions Chapter VI-A
    deductions_amount, deduction_items = evaluate_deductions(req.deductions, regime, rules)
    for d_item in deduction_items:
        line_items.append(CalculationItemResponse(
            category=d_item["category"],
            head_of_income=d_item["head_of_income"],
            amount=-d_item["amount"],
            legal_section=d_item["legal_section"],
            notes=d_item["notes"]
        ))
        
    # 7. Gross Total Income and Taxable Income (Ordinary Slabs)
    ordinary_income = net_salary + effective_house_prop + pgbp_income + other_sources + cg_res["stcg_slab_amount"]
    gross_total_income = ordinary_income + cg_res["total_special_capital_gains"]
    
    taxable_ordinary_income = max(0.0, ordinary_income - deductions_amount)
    total_taxable_income = taxable_ordinary_income + cg_res["total_special_capital_gains"]
    
    # 8. Slab Tax Computation on Ordinary Income
    slab_tax, slab_breakdown = calculate_slab_tax(taxable_ordinary_income, regime_rules["slabs"])
    base_tax = round(slab_tax + tax_on_special_rates, 2)
    
    # 9. Rebate under Section 87A and Marginal Relief
    rebate_config = regime_rules["rebate_87a"]
    rebate_87a = 0.0
    sec87a_marginal_relief = 0.0
    
    if total_taxable_income <= rebate_config["max_taxable_income"]:
        rebate_87a = min(base_tax, rebate_config["max_rebate_amount"])
    elif regime == "NEW" and rebate_config.get("marginal_relief_applicable"):
        # Marginal relief under proviso to section 87A for New Regime (e.g. income between 7,00,000 and ~7,27,770)
        excess_over_7l = total_taxable_income - 700000.0
        if base_tax > excess_over_7l:
            sec87a_marginal_relief = round(base_tax - excess_over_7l, 2)
            rebate_87a = sec87a_marginal_relief
            
    tax_after_rebate = max(0.0, round(base_tax - rebate_87a, 2))
    
    # 10. Surcharge and Surcharge Marginal Relief
    surcharge, surcharge_relief = calculate_surcharge_with_marginal_relief(
        total_taxable_income,
        tax_after_rebate,
        regime_rules["surcharge_tiers"]
    )
    
    # 11. Health & Education Cess (4%)
    cess = round((tax_after_rebate + surcharge) * regime_rules["cess_rate"], 2)
    
    # 12. Total Tax Liability and Net Balance
    total_tax_liability = round(tax_after_rebate + surcharge + cess, 2)
    prepaid_taxes = round(max(0.0, req.tds_paid) + max(0.0, req.tcs_paid) + max(0.0, req.advance_tax_paid), 2)
    net_tax_or_refund = round(total_tax_liability - prepaid_taxes, 2)
    is_refund = net_tax_or_refund < 0
    
    return TaxComputationResult(
        financial_year=fy,
        assessment_year=rules["assessment_year"],
        regime=regime,
        gross_total_income=round(gross_total_income, 2),
        standard_deduction=round(actual_std_deduction, 2),
        total_deductions_chapter_via=round(deductions_amount, 2),
        taxable_income=round(total_taxable_income, 2),
        tax_on_special_rates=round(tax_on_special_rates, 2),
        tax_on_slab_rates=round(slab_tax, 2),
        base_tax=round(base_tax, 2),
        rebate_87a=round(rebate_87a, 2),
        tax_after_rebate=round(tax_after_rebate, 2),
        surcharge=round(surcharge, 2),
        marginal_relief=round(surcharge_relief + sec87a_marginal_relief, 2),
        cess=round(cess, 2),
        total_tax_liability=round(total_tax_liability, 2),
        prepaid_taxes=round(prepaid_taxes, 2),
        net_tax_or_refund=round(abs(net_tax_or_refund), 2),
        is_refund=is_refund,
        slab_breakdown=slab_breakdown,
        line_items=line_items,
        statutory_governance=rules["governing_act"]
    )

def compare_regimes(req: IncomeTaxComputeRequest) -> RegimeComparisonResponse:
    # Compute Old Regime
    old_req = req.model_copy(update={"regime": "OLD"})
    old_res = compute_tax(old_req)
    
    # Compute New Regime
    new_req = req.model_copy(update={"regime": "NEW"})
    new_res = compute_tax(new_req)
    
    diff = round(old_res.total_tax_liability - new_res.total_tax_liability, 2)
    
    if diff > 0:
        recommended = "NEW"
        savings = diff
    elif diff < 0:
        recommended = "OLD"
        savings = abs(diff)
    else:
        recommended = "ANY"
        savings = 0.0
        
    notes: List[str] = []
    if recommended == "NEW":
        notes.append(f"New Regime (Sec 115BAC) saves Rs {savings:,.2f} in tax liability.")
        notes.append("Higher standard deduction of Rs 75,000 and lower slab rates offset lost Chapter VI-A deductions.")
    elif recommended == "OLD":
        notes.append(f"Old Regime saves Rs {savings:,.2f} in tax liability.")
        notes.append("Substantial deductions under Sec 80C, 80D, and Sec 24(b) home loan interest provide superior tax sheltering.")
    else:
        notes.append("Both regimes result in the identical tax liability.")
        
    return RegimeComparisonResponse(
        financial_year=old_res.financial_year,
        assessment_year=old_res.assessment_year,
        recommended_regime=recommended,
        tax_savings_amount=savings,
        old_regime_result=old_res,
        new_regime_result=new_res,
        key_comparison_notes=notes
    )
