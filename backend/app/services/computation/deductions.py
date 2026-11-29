"""
Deductions & Exemptions Evaluation Module.
Enforces statutory caps for Chapter VI-A and Section 24(b) across Old and New Regimes.
"""

from typing import Dict, Any, List, Tuple
from app.schemas.computation import DeductionsInput

def evaluate_deductions(
    deductions: DeductionsInput,
    regime: str,
    rules: Dict[str, Any]
) -> Tuple[float, List[Dict[str, Any]]]:
    regime_rules = rules["old_regime"] if regime.upper() == "OLD" else rules["new_regime"]
    allowed_config = regime_rules["allowed_deductions"]
    
    total_deductions = 0.0
    line_items: List[Dict[str, Any]] = []
    
    if regime.upper() == "OLD":
        # 1. Section 80C
        claim_80c = min(deductions.section_80c, allowed_config["section_80c_cap"])
        if claim_80c > 0:
            total_deductions += claim_80c
            line_items.append({
                "category": "SECTION_80C",
                "head_of_income": "CHAPTER_VIA",
                "amount": claim_80c,
                "legal_section": "Sec 80C",
                "notes": f"Claimed Rs {deductions.section_80c:,.2f}, capped at statutory limit of Rs 1,50,000"
            })
            
        # 2. Section 80D (Self & Family)
        claim_80d_self = min(deductions.section_80d_self, allowed_config["section_80d_self_cap"])
        if claim_80d_self > 0:
            total_deductions += claim_80d_self
            line_items.append({
                "category": "SECTION_80D_SELF",
                "head_of_income": "CHAPTER_VIA",
                "amount": claim_80d_self,
                "legal_section": "Sec 80D(2)(a)",
                "notes": f"Health insurance self/family: Rs {claim_80d_self:,.2f}"
            })
            
        # 3. Section 80D (Parents)
        claim_80d_parents = min(deductions.section_80d_parents, allowed_config["section_80d_parents_cap"])
        if claim_80d_parents > 0:
            total_deductions += claim_80d_parents
            line_items.append({
                "category": "SECTION_80D_PARENTS",
                "head_of_income": "CHAPTER_VIA",
                "amount": claim_80d_parents,
                "legal_section": "Sec 80D(2)(b)",
                "notes": f"Health insurance parents: Rs {claim_80d_parents:,.2f}"
            })

        # 4. Section 80CCD(1B) - Additional NPS
        claim_80ccd_1b = min(deductions.section_80ccd_1b, allowed_config["section_80ccd_1b_cap"])
        if claim_80ccd_1b > 0:
            total_deductions += claim_80ccd_1b
            line_items.append({
                "category": "SECTION_80CCD_1B",
                "head_of_income": "CHAPTER_VIA",
                "amount": claim_80ccd_1b,
                "legal_section": "Sec 80CCD(1B)",
                "notes": f"Additional voluntary NPS contribution: Rs {claim_80ccd_1b:,.2f}"
            })

        # 5. Section 80CCD(2) - Employer NPS
        if deductions.section_80ccd_2 > 0:
            total_deductions += deductions.section_80ccd_2
            line_items.append({
                "category": "SECTION_80CCD_2",
                "head_of_income": "CHAPTER_VIA",
                "amount": deductions.section_80ccd_2,
                "legal_section": "Sec 80CCD(2)",
                "notes": f"Employer NPS contribution: Rs {deductions.section_80ccd_2:,.2f}"
            })

        # 6. Section 24(b) - Home Loan Interest (Self-Occupied)
        claim_24b = min(deductions.section_24b_home_loan_interest, allowed_config["section_24b_self_occupied_cap"])
        if claim_24b > 0:
            total_deductions += claim_24b
            line_items.append({
                "category": "SECTION_24B_HOME_LOAN",
                "head_of_income": "HOUSE_PROPERTY",
                "amount": claim_24b,
                "legal_section": "Sec 24(b)",
                "notes": f"Home loan interest for self-occupied house capped at Rs 2,00,000"
            })

        # 7. Section 80TTA
        claim_80tta = min(deductions.section_80tta_ttb, allowed_config["section_80tta_cap"])
        if claim_80tta > 0:
            total_deductions += claim_80tta
            line_items.append({
                "category": "SECTION_80TTA",
                "head_of_income": "CHAPTER_VIA",
                "amount": claim_80tta,
                "legal_section": "Sec 80TTA",
                "notes": f"Savings bank interest deduction: Rs {claim_80tta:,.2f}"
            })

        # 8. Section 80G
        if deductions.section_80g_donations > 0:
            total_deductions += deductions.section_80g_donations
            line_items.append({
                "category": "SECTION_80G",
                "head_of_income": "CHAPTER_VIA",
                "amount": deductions.section_80g_donations,
                "legal_section": "Sec 80G",
                "notes": f"Eligible charitable donations: Rs {deductions.section_80g_donations:,.2f}"
            })
            
    else: # NEW REGIME (Section 115BAC)
        # In New Regime, Chapter VI-A deductions are disallowed EXCEPT Section 80CCD(2)
        if deductions.section_80ccd_2 > 0:
            total_deductions += deductions.section_80ccd_2
            line_items.append({
                "category": "SECTION_80CCD_2",
                "head_of_income": "CHAPTER_VIA",
                "amount": deductions.section_80ccd_2,
                "legal_section": "Sec 80CCD(2)",
                "notes": "Employer contribution to NPS allowed under Section 115BAC(2)"
            })
            
        # Log disallowed items for audit transparency
        disallowed_items = []
        if deductions.section_80c > 0:
            disallowed_items.append(f"Sec 80C (Rs {deductions.section_80c:,.2f})")
        if deductions.section_80d_self > 0 or deductions.section_80d_parents > 0:
            disallowed_items.append("Sec 80D")
        if deductions.section_24b_home_loan_interest > 0:
            disallowed_items.append(f"Sec 24(b) (Rs {deductions.section_24b_home_loan_interest:,.2f})")
            
        if disallowed_items:
            line_items.append({
                "category": "NEW_REGIME_DISALLOWANCES",
                "head_of_income": "CHAPTER_VIA",
                "amount": 0.0,
                "legal_section": "Sec 115BAC(2)",
                "notes": f"Disallowed in New Regime: {', '.join(disallowed_items)}"
            })

    return round(total_deductions, 2), line_items
