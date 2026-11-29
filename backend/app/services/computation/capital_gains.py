"""
Deterministic Capital Gains Computation Engine.
Factors in the Finance (No. 2) Act, 2024 statutory cutoff (July 23, 2024).
Never uses LLM heuristics for arithmetic.
"""

from typing import Dict, Any, Tuple
from app.schemas.computation import CapitalGainsInput

def compute_capital_gains_tax(
    cg_input: CapitalGainsInput,
    rules: Dict[str, Any]
) -> Dict[str, Any]:
    cg_rules = rules["capital_gains_transition"]
    
    stcg_111a_pre = max(0.0, cg_input.stcg_111a_pre_july24)
    stcg_111a_post = max(0.0, cg_input.stcg_111a_post_july24)
    ltcg_112a_pre = max(0.0, cg_input.ltcg_112a_pre_july24)
    ltcg_112a_post = max(0.0, cg_input.ltcg_112a_post_july24)
    ltcg_other = max(0.0, cg_input.ltcg_other_property)
    stcg_slab = max(0.0, cg_input.stcg_slab_rate)
    
    # 1. STCG Tax
    # Pre-cutoff: 15%
    tax_stcg_pre = round(stcg_111a_pre * cg_rules["stcg_111a_pre"], 2)
    # Post-cutoff: 20%
    tax_stcg_post = round(stcg_111a_post * cg_rules["stcg_111a_post"], 2)
    total_stcg_special_tax = tax_stcg_pre + tax_stcg_post
    
    # 2. LTCG Tax u/s 112A with statutory exemption
    # Under Finance Act (No. 2) 2024, the aggregate exemption limit is Rs 1,25,000 for FY 2024-25 onwards.
    exemption_pool = cg_rules["ltcg_112a_exemption_post"] if (ltcg_112a_post > 0 or ltcg_112a_pre > 0) else 0.0
    
    # Beneficial ordering: Apply exemption to 12.5% gains first to maximize taxpayer benefit
    exempt_post = min(ltcg_112a_post, exemption_pool)
    remaining_exemption = exemption_pool - exempt_post
    exempt_pre = min(ltcg_112a_pre, remaining_exemption)
    
    taxable_ltcg_post = max(0.0, ltcg_112a_post - exempt_post)
    taxable_ltcg_pre = max(0.0, ltcg_112a_pre - exempt_pre)
    
    tax_ltcg_112a_pre = round(taxable_ltcg_pre * cg_rules["ltcg_112a_pre"], 2) # 10%
    tax_ltcg_112a_post = round(taxable_ltcg_post * cg_rules["ltcg_112a_post"], 2) # 12.5%
    
    # 3. LTCG Other (unlisted shares, real estate without indexation post-budget)
    tax_ltcg_other = round(ltcg_other * cg_rules["ltcg_other_property_post"], 2) # 12.5%
    
    total_special_rate_tax = (
        total_stcg_special_tax +
        tax_ltcg_112a_pre +
        tax_ltcg_112a_post +
        tax_ltcg_other
    )
    
    total_special_capital_gains = (
        stcg_111a_pre +
        stcg_111a_post +
        ltcg_112a_pre +
        ltcg_112a_post +
        ltcg_other
    )
    
    return {
        "stcg_111a_pre_amount": stcg_111a_pre,
        "stcg_111a_pre_tax": tax_stcg_pre,
        "stcg_111a_post_amount": stcg_111a_post,
        "stcg_111a_post_tax": tax_stcg_post,
        "ltcg_112a_pre_amount": ltcg_112a_pre,
        "ltcg_112a_pre_taxable": taxable_ltcg_pre,
        "ltcg_112a_pre_tax": tax_ltcg_112a_pre,
        "ltcg_112a_post_amount": ltcg_112a_post,
        "ltcg_112a_post_taxable": taxable_ltcg_post,
        "ltcg_112a_post_tax": tax_ltcg_112a_post,
        "ltcg_112a_total_exemption_availed": exempt_post + exempt_pre,
        "ltcg_other_amount": ltcg_other,
        "ltcg_other_tax": tax_ltcg_other,
        "stcg_slab_amount": stcg_slab, # to be taxed with ordinary income
        "total_special_rate_tax": round(total_special_rate_tax, 2),
        "total_special_capital_gains": total_special_capital_gains,
    }
