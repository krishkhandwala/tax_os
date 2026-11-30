"""
Unit Tests for TaxOS Deterministic Tax Engine
Verifies statutory rates, thresholds, and calculations under Finance (No. 2) Act, 2024.
"""

import pytest
from backend.tax_engine.engine import DeterministicTaxEngine


def test_salary_standard_deduction_new_regime():
    res = DeterministicTaxEngine.compute_salary_income(
        basic_pay=1200000.0,
        is_new_regime=True
    )
    # Standard deduction should be 75,000 for New Regime
    assert res["exemptions_and_deductions"] == 75000.0
    assert res["net_taxable_salary"] == 1125000.0


def test_capital_gains_112a_post_budget_2024():
    # LTCG of 3,50,000: Exemption 1,25,000, Taxable 2,25,000 @ 12.5% = 28,125
    res = DeterministicTaxEngine.compute_capital_gains(
        ltcg_listed_equity=350000.0
    )
    assert res["special_rate_tax"] == 28125.0


def test_capital_gains_111a_post_budget_2024():
    # STCG of 2,00,000 @ 20% = 40,000
    res = DeterministicTaxEngine.compute_capital_gains(
        stcg_listed_equity=200000.0
    )
    assert res["special_rate_tax"] == 40000.0


def test_regime_comparison_low_income_rebate():
    # Taxable income under 7L in new regime -> zero tax
    res = DeterministicTaxEngine.compute_regime_comparison(
        salary=750000.0  # 750k - 75k = 675k <= 700k
    )
    assert res["new_regime"]["total_tax"] == 0.0
    assert res["recommended_regime"] == "NEW_REGIME"


def test_tds_without_pan_penalty_206aa():
    # Missing PAN triggers 20% minimum rate under Section 206AA
    res = DeterministicTaxEngine.compute_tds(
        section_code="194C_INDIVIDUAL",
        amount=50000.0,
        has_pan=False
    )
    assert res["pan_penalty_applied"] is True
    assert res["effective_rate_percent"] == 20.0
    assert res["tds_deducted"] == 10000.0
