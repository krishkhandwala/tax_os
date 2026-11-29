"""
Statutory Tax Rules Configuration for India Income Tax.
All rates, slabs, thresholds, and limits are centrally declared and versioned.
No magic numbers or scattered tax constants across the codebase.
"""

from typing import Dict, Any, List

TAX_RULES_BY_FY: Dict[str, Any] = {
    "2024-25": {
        "assessment_year": "2025-26",
        "governing_act": "Income-tax Act, 1961 as amended by Finance (No. 2) Act, 2024",
        "old_regime": {
            "standard_deduction_salary": 50000.0,
            "slabs": [
                {"min": 0.0, "max": 250000.0, "rate": 0.0},
                {"min": 250000.0, "max": 500000.0, "rate": 0.05},
                {"min": 500000.0, "max": 1000000.0, "rate": 0.20},
                {"min": 1000000.0, "max": float("inf"), "rate": 0.30},
            ],
            "rebate_87a": {
                "max_taxable_income": 500000.0,
                "max_rebate_amount": 12500.0,
            },
            "surcharge_tiers": [
                {"min": 5000000.0, "max": 10000000.0, "rate": 0.10},
                {"min": 10000000.0, "max": 20000000.0, "rate": 0.15},
                {"min": 20000000.0, "max": 50000000.0, "rate": 0.25},
                {"min": 50000000.0, "max": float("inf"), "rate": 0.37},
            ],
            "max_surcharge_capital_gains": 0.15,
            "cess_rate": 0.04,
            "allowed_deductions": {
                "section_80c_cap": 150000.0,
                "section_80ccd_1b_cap": 50000.0,
                "section_24b_self_occupied_cap": 200000.0,
                "section_80d_self_cap": 25000.0,
                "section_80d_parents_cap": 25000.0,
                "section_80tta_cap": 10000.0,
            }
        },
        "new_regime": { # Section 115BAC as updated by Finance (No. 2) Act, 2024
            "standard_deduction_salary": 75000.0, # Increased from 50k to 75k
            "slabs": [
                {"min": 0.0, "max": 300000.0, "rate": 0.0},
                {"min": 300000.0, "max": 700000.0, "rate": 0.05},
                {"min": 700000.0, "max": 1000000.0, "rate": 0.10},
                {"min": 1000000.0, "max": 1200000.0, "rate": 0.15},
                {"min": 1200000.0, "max": 1500000.0, "rate": 0.20},
                {"min": 1500000.0, "max": float("inf"), "rate": 0.30},
            ],
            "rebate_87a": {
                "max_taxable_income": 700000.0,
                "max_rebate_amount": 25000.0, # (400000 * 0.05) = 20,000 or up to 25,000
                "marginal_relief_applicable": True,
            },
            "surcharge_tiers": [
                {"min": 5000000.0, "max": 10000000.0, "rate": 0.10},
                {"min": 10000000.0, "max": 20000000.0, "rate": 0.15},
                {"min": 20000000.0, "max": float("inf"), "rate": 0.25}, # Capped at 25% under 115BAC
            ],
            "max_surcharge_capital_gains": 0.15,
            "cess_rate": 0.04,
            "allowed_deductions": {
                "section_80ccd_2_allowed": True, # Employer contribution to NPS
                "chapter_via_allowed": False, # 80C, 80D, 80CCD(1B) disallowed
                "section_24b_self_occupied_allowed": False, # Disallowed under 115BAC
            }
        },
        "capital_gains_transition": {
            "cutoff_date": "2024-07-23",
            "stcg_111a_pre": 0.15,
            "stcg_111a_post": 0.20,
            "ltcg_112a_pre": 0.10,
            "ltcg_112a_post": 0.125,
            "ltcg_112a_exemption_pre": 100000.0,
            "ltcg_112a_exemption_post": 125000.0,
            "ltcg_other_property_post": 0.125, # without indexation
        }
    },
    "2025-26": {
        "assessment_year": "2026-27",
        "governing_act": "Income-tax Act, 1961 as amended by Finance Act, 2025 (Transitional ITA 2025 Framework)",
        "old_regime": {
            "standard_deduction_salary": 50000.0,
            "slabs": [
                {"min": 0.0, "max": 250000.0, "rate": 0.0},
                {"min": 250000.0, "max": 500000.0, "rate": 0.05},
                {"min": 500000.0, "max": 1000000.0, "rate": 0.20},
                {"min": 1000000.0, "max": float("inf"), "rate": 0.30},
            ],
            "rebate_87a": {
                "max_taxable_income": 500000.0,
                "max_rebate_amount": 12500.0,
            },
            "surcharge_tiers": [
                {"min": 5000000.0, "max": 10000000.0, "rate": 0.10},
                {"min": 10000000.0, "max": 20000000.0, "rate": 0.15},
                {"min": 20000000.0, "max": 50000000.0, "rate": 0.25},
                {"min": 50000000.0, "max": float("inf"), "rate": 0.37},
            ],
            "max_surcharge_capital_gains": 0.15,
            "cess_rate": 0.04,
            "allowed_deductions": {
                "section_80c_cap": 150000.0,
                "section_80ccd_1b_cap": 50000.0,
                "section_24b_self_occupied_cap": 200000.0,
                "section_80d_self_cap": 25000.0,
                "section_80d_parents_cap": 25000.0,
                "section_80tta_cap": 10000.0,
            }
        },
        "new_regime": {
            "standard_deduction_salary": 75000.0,
            "slabs": [
                {"min": 0.0, "max": 300000.0, "rate": 0.0},
                {"min": 300000.0, "max": 700000.0, "rate": 0.05},
                {"min": 700000.0, "max": 1000000.0, "rate": 0.10},
                {"min": 1000000.0, "max": 1200000.0, "rate": 0.15},
                {"min": 1200000.0, "max": 1500000.0, "rate": 0.20},
                {"min": 1500000.0, "max": float("inf"), "rate": 0.30},
            ],
            "rebate_87a": {
                "max_taxable_income": 700000.0,
                "max_rebate_amount": 25000.0,
                "marginal_relief_applicable": True,
            },
            "surcharge_tiers": [
                {"min": 5000000.0, "max": 10000000.0, "rate": 0.10},
                {"min": 10000000.0, "max": 20000000.0, "rate": 0.15},
                {"min": 20000000.0, "max": float("inf"), "rate": 0.25},
            ],
            "max_surcharge_capital_gains": 0.15,
            "cess_rate": 0.04,
            "allowed_deductions": {
                "section_80ccd_2_allowed": True,
                "chapter_via_allowed": False,
                "section_24b_self_occupied_allowed": False,
            }
        },
        "capital_gains_transition": {
            "cutoff_date": "2024-07-23",
            "stcg_111a_pre": 0.15,
            "stcg_111a_post": 0.20,
            "ltcg_112a_pre": 0.10,
            "ltcg_112a_post": 0.125,
            "ltcg_112a_exemption_pre": 100000.0,
            "ltcg_112a_exemption_post": 125000.0,
            "ltcg_other_property_post": 0.125,
        }
    }
}

def get_rules_for_fy(financial_year: str) -> Dict[str, Any]:
    if financial_year not in TAX_RULES_BY_FY:
        # Default gracefully to latest active year
        return TAX_RULES_BY_FY["2024-25"]
    return TAX_RULES_BY_FY[financial_year]
