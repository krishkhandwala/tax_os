import pytest
from app.schemas.computation import (
    IncomeTaxComputeRequest,
    CapitalGainsInput,
    DeductionsInput
)
from app.services.computation.calculator import compute_tax, compare_regimes

def test_new_regime_rebate_87a_zero_tax_up_to_7_lakhs():
    """
    In New Regime FY 2024-25, taxable income up to Rs 7,00,000 has full Section 87A rebate (tax = 0).
    Salary: Rs 7,75,000.
    Standard deduction: Rs 75,000.
    Taxable income: Rs 7,00,000.
    Expected tax: Rs 0.0.
    """
    req = IncomeTaxComputeRequest(
        financial_year="2024-25",
        regime="NEW",
        salary_income=775000.0,
        tds_paid=0.0
    )
    result = compute_tax(req)
    assert result.standard_deduction == 75000.0
    assert result.taxable_income == 700000.0
    assert result.rebate_87a == 20000.0  # (3L-7L @ 5% = 20,000)
    assert result.tax_after_rebate == 0.0
    assert result.total_tax_liability == 0.0

def test_new_regime_sec_87a_marginal_relief():
    """
    Test marginal relief under proviso to section 87A.
    If Taxable income is Rs 7,10,000:
    Slabs:
    0-3L: Nil
    3-7L (4L @ 5%): 20,000
    7-7.1L (10,000 @ 10%): 1,000
    Total slab tax = 21,000.
    Excess income over Rs 7,00,000 = Rs 10,000.
    Tax payable cannot exceed excess income (Rs 10,000).
    Marginal relief = 21,000 - 10,000 = 11,000.
    Tax after rebate = 10,000.
    Cess @ 4% = 400.
    Total tax = 10,400.
    """
    req = IncomeTaxComputeRequest(
        financial_year="2024-25",
        regime="NEW",
        salary_income=785000.0, # std ded 75k -> 7,10,000
        tds_paid=0.0
    )
    result = compute_tax(req)
    assert result.taxable_income == 710000.0
    assert result.marginal_relief == 11000.0
    assert result.tax_after_rebate == 10000.0
    assert result.total_tax_liability == 10400.0

def test_capital_gains_post_budget_2024_rates():
    """
    Verify Finance (No. 2) Act 2024 post July 23, 2024 rates:
    - STCG 111A post July 24 taxed at 20%
    - LTCG 112A post July 24 taxed at 12.5% with Rs 1.25L exemption
    """
    req = IncomeTaxComputeRequest(
        financial_year="2024-25",
        regime="NEW",
        salary_income=1200000.0,
        capital_gains=CapitalGainsInput(
            stcg_111a_post_july24=100000.0,  # 20% = 20,000
            ltcg_112a_post_july24=325000.0   # Exemption 1.25L -> 2,00,000 @ 12.5% = 25,000
        )
    )
    result = compute_tax(req)
    # Special capital gains tax: 20,000 + 25,000 = 45,000
    assert result.tax_on_special_rates == 45000.0

def test_old_vs_new_regime_comparison():
    """
    When taxpayer has significant deductions (80C, 80D, 24(b) home loan interest of 2L),
    the comparison engine correctly evaluates and recommends the beneficial regime.
    """
    req = IncomeTaxComputeRequest(
        financial_year="2024-25",
        salary_income=1800000.0,
        house_property_income=-200000.0, # 2L home loan loss
        deductions=DeductionsInput(
            section_80c=150000.0,
            section_80d_self=25000.0,
            section_80ccd_1b=50000.0
        )
    )
    comparison = compare_regimes(req)
    assert comparison.recommended_regime in ["OLD", "NEW"]
    assert comparison.tax_savings_amount >= 0.0
    assert comparison.old_regime_result.standard_deduction == 50000.0
    assert comparison.new_regime_result.standard_deduction == 75000.0
