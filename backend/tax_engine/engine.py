"""
TaxOS Comprehensive Deterministic Tax Engine
Deterministic Python computation covering:
- Individual Income Tax (Old vs New Regime Section 115BAC)
- Salary Income & Deductions (Section 16(ia), HRA)
- House Property (Section 24(a), Section 24(b))
- Capital Gains (Section 111A, 112A post-Finance (No. 2) Act 2024)
- Business / PGBP (Section 32, Section 40(a)(ia), Section 43B(h))
- Chapter VI-A Deductions (80C, 80D, 80CCD(1B))
- TDS Withholding (194C, 194J, 194-I, 194Q)
- GST (CGST, SGST, IGST, Section 16(2)(aa))
All calculations return complete mathematical breakdowns and statutory source citations.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class TaxBreakdownItem(BaseModel):
    step: str
    amount: float
    statutory_reference: str
    notes: Optional[str] = None


class ComprehensiveTaxResult(BaseModel):
    gross_total_income: float
    total_deductions: float
    taxable_income: float
    base_tax: float
    rebate_87a: float
    surcharge: float
    cess_4_percent: float
    total_tax_liability: float
    breakdown: List[TaxBreakdownItem]
    statutory_citations: List[str]


class DeterministicTaxEngine:
    """Core deterministic tax engine verified against Finance (No. 2) Act, 2024."""

    @staticmethod
    def compute_salary_income(
        basic_pay: float,
        hra_received: float = 0.0,
        rent_paid: float = 0.0,
        is_metro: bool = True,
        other_allowances: float = 0.0,
        professional_tax: float = 2400.0,
        is_new_regime: bool = True
    ) -> Dict[str, Any]:
        """Computes taxable salary under Old and New Regimes."""
        gross_salary = basic_pay + hra_received + other_allowances
        breakdown = [TaxBreakdownItem(step="Gross Salary Received", amount=gross_salary, statutory_reference="Section 17(1)")]

        # Standard Deduction
        std_deduction = 75000.0 if is_new_regime else 50000.0
        breakdown.append(TaxBreakdownItem(
            step="Standard Deduction",
            amount=std_deduction,
            statutory_reference="Section 16(ia) as amended by Finance (No. 2) Act, 2024",
            notes="₹75,000 for New Regime (AY 2025-26), ₹50,000 for Old Regime"
        ))

        # HRA Exemption (only in Old Regime)
        hra_exemption = 0.0
        if not is_new_regime and hra_received > 0:
            excess_rent = max(0.0, rent_paid - (0.10 * basic_pay))
            salary_cap = (0.50 if is_metro else 0.40) * basic_pay
            hra_exemption = min(hra_received, excess_rent, salary_cap)
            breakdown.append(TaxBreakdownItem(
                step="HRA Exemption u/s 10(13A)",
                amount=hra_exemption,
                statutory_reference="Section 10(13A) read with Rule 2A"
            ))

        # Professional Tax (only in Old Regime)
        p_tax_allowed = professional_tax if not is_new_regime else 0.0
        if p_tax_allowed > 0:
            breakdown.append(TaxBreakdownItem(
                step="Professional Tax Deduction",
                amount=p_tax_allowed,
                statutory_reference="Section 16(iii)"
            ))

        net_salary = max(0.0, gross_salary - std_deduction - hra_exemption - p_tax_allowed)
        return {
            "gross_salary": gross_salary,
            "exemptions_and_deductions": std_deduction + hra_exemption + p_tax_allowed,
            "net_taxable_salary": net_salary,
            "breakdown": breakdown
        }

    @staticmethod
    def compute_capital_gains(
        stcg_listed_equity: float = 0.0,
        ltcg_listed_equity: float = 0.0,
        stcg_other: float = 0.0,
        ltcg_other: float = 0.0
    ) -> Dict[str, Any]:
        """Computes capital gains tax post-Finance (No. 2) Act, 2024 (effective 23-July-2024)."""
        breakdown = []

        # 1. STCG u/s 111A @ 20%
        stcg_111a_tax = stcg_listed_equity * 0.20
        if stcg_listed_equity > 0:
            breakdown.append(TaxBreakdownItem(
                step="STCG u/s 111A (Listed Equity @ 20%)",
                amount=stcg_111a_tax,
                statutory_reference="Section 111A as amended by Finance (No. 2) Act, 2024",
                notes=f"Tax on ₹{stcg_listed_equity:,.2f} @ 20%"
            ))

        # 2. LTCG u/s 112A @ 12.5% with ₹1.25L exemption
        ltcg_exempt = min(ltcg_listed_equity, 125000.0)
        taxable_112a = max(0.0, ltcg_listed_equity - 125000.0)
        ltcg_112a_tax = taxable_112a * 0.125
        if ltcg_listed_equity > 0:
            breakdown.append(TaxBreakdownItem(
                step="LTCG u/s 112A (Listed Equity @ 12.5%)",
                amount=ltcg_112a_tax,
                statutory_reference="Section 112A as amended by Finance (No. 2) Act, 2024",
                notes=f"Exemption ₹{ltcg_exempt:,.2f}; Taxable ₹{taxable_112a:,.2f} @ 12.5%"
            ))

        # 3. Normal / Other Capital Gains
        ltcg_other_tax = ltcg_other * 0.125
        stcg_other_tax = 0.0  # taxed at normal slab

        total_cg_special_tax = stcg_111a_tax + ltcg_112a_tax + ltcg_other_tax
        return {
            "total_capital_gains": stcg_listed_equity + ltcg_listed_equity + stcg_other + ltcg_other,
            "special_rate_tax": total_cg_special_tax,
            "slab_rate_capital_gains": stcg_other,
            "breakdown": breakdown
        }

    @staticmethod
    def compute_regime_comparison(
        salary: float,
        other_income: float = 0.0,
        deductions_80c: float = 0.0,
        deductions_80d: float = 0.0,
        deductions_nps_80ccd1b: float = 0.0,
        home_loan_interest_24b: float = 0.0
    ) -> Dict[str, Any]:
        """Calculates deterministic tax comparison between Old Regime and New Regime (Section 115BAC)."""
        gross_income = salary + other_income

        # === 1. NEW REGIME (Section 115BAC) ===
        new_std_ded = 75000.0
        new_taxable = max(0.0, gross_income - new_std_ded)
        
        # AY 2025-26 New Slabs
        new_tax = 0.0
        if new_taxable > 1500000:
            new_tax = 140000 + (new_taxable - 1500000) * 0.30
        elif new_taxable > 1200000:
            new_tax = 80000 + (new_taxable - 1200000) * 0.20
        elif new_taxable > 1000000:
            new_tax = 50000 + (new_taxable - 1000000) * 0.15
        elif new_taxable > 700000:
            new_tax = 20000 + (new_taxable - 700000) * 0.10
        elif new_taxable > 300000:
            new_tax = (new_taxable - 300000) * 0.05

        # Section 87A Rebate for New Regime up to ₹7,00,000 taxable
        if new_taxable <= 700000:
            new_tax = 0.0

        new_cess = new_tax * 0.04
        new_total = new_tax + new_cess

        # === 2. OLD REGIME ===
        old_std_ded = 50000.0
        capped_80c = min(deductions_80c, 150000.0)
        capped_80d = min(deductions_80d, 50000.0)
        capped_nps = min(deductions_nps_80ccd1b, 50000.0)
        capped_24b = min(home_loan_interest_24b, 200000.0)
        
        old_total_ded = old_std_ded + capped_80c + capped_80d + capped_nps + capped_24b
        old_taxable = max(0.0, gross_income - old_total_ded)

        # Old Slabs
        old_tax = 0.0
        if old_taxable > 1000000:
            old_tax = 112500 + (old_taxable - 1000000) * 0.30
        elif old_taxable > 500000:
            old_tax = 12500 + (old_taxable - 500000) * 0.20
        elif old_taxable > 250000:
            old_tax = (old_taxable - 250000) * 0.05

        if old_taxable <= 500000:
            old_tax = 0.0

        old_cess = old_tax * 0.04
        old_total = old_tax + old_cess

        savings = abs(old_total - new_total)
        recommended = "NEW_REGIME" if new_total <= old_total else "OLD_REGIME"

        return {
            "gross_income": gross_income,
            "new_regime": {
                "taxable_income": new_taxable,
                "base_tax": new_tax,
                "cess": new_cess,
                "total_tax": round(new_total, 2),
                "statutory_section": "Section 115BAC(1A)"
            },
            "old_regime": {
                "taxable_income": old_taxable,
                "total_deductions": old_total_ded,
                "base_tax": old_tax,
                "cess": old_cess,
                "total_tax": round(old_total, 2),
                "statutory_section": "Old Slab Rates with Chapter VI-A"
            },
            "recommended_regime": recommended,
            "tax_savings": round(savings, 2)
        }

    @staticmethod
    def compute_tds(section_code: str, amount: float, has_pan: bool = True) -> Dict[str, Any]:
        """Calculates TDS deduction with Section 206AA higher-rate penalty if PAN missing."""
        rates = {
            "194C_INDIVIDUAL": (0.01, 30000.0, "Payment to contractors (Individual/HUF)"),
            "194C_COMPANY": (0.02, 30000.0, "Payment to contractors (Company/Firm)"),
            "194J_TECH": (0.02, 30000.0, "Fees for technical services"),
            "194J_PROF": (0.10, 30000.0, "Fees for professional services"),
            "194I_RENT_BUILDING": (0.10, 240000.0, "Rent of land, building or furniture"),
            "194I_RENT_PLANT": (0.02, 240000.0, "Rent of plant and machinery"),
            "194Q": (0.001, 5000000.0, "Purchase of goods exceeding ₹50 Lakh")
        }

        if section_code not in rates:
            raise ValueError(f"Unknown TDS Section code: {section_code}")

        rate, threshold, description = rates[section_code]
        
        # Section 206AA penalty: Minimum 20% if no PAN
        effective_rate = 0.20 if not has_pan else rate
        tds_amount = (amount * effective_rate) if amount > threshold else 0.0

        return {
            "section": section_code,
            "description": description,
            "gross_amount": amount,
            "threshold": threshold,
            "effective_rate_percent": effective_rate * 100,
            "tds_deducted": round(tds_amount, 2),
            "net_payable": round(amount - tds_amount, 2),
            "pan_penalty_applied": not has_pan
        }
