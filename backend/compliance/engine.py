"""
TaxOS Compliance & Statutory Calendar Engine
Tracks statutory filing deadlines, advance tax schedules, and penalty estimations.
"""

from typing import List, Dict, Any


class StatutoryObligation:
    def __init__(self, code: str, title: str, act: str, due_date: str, periodicity: str, section: str, late_fee_section: str):
        self.code = code
        self.title = title
        self.act = act
        self.due_date = due_date
        self.periodicity = periodicity
        self.section = section
        self.late_fee_section = late_fee_section


class ComplianceEngine:
    """Manages Indian statutory compliance calendars and computes delay interest/penalties."""

    STATUTORY_CALENDAR = [
        StatutoryObligation("ITR_CORPORATE", "Corporate Income Tax Return (Audit Cases)", "Income Tax Act, 1961", "2024-10-31", "Annual", "Section 139(1)", "Section 234A & Section 234F"),
        StatutoryObligation("ITR_NON_AUDIT", "Individual & Non-Audit Assessees ITR", "Income Tax Act, 1961", "2024-07-31", "Annual", "Section 139(1)", "Section 234A & Section 234F"),
        StatutoryObligation("TAX_AUDIT_REPORT", "Tax Audit Report Filing Form 3CA/3CB-3CD", "Income Tax Act, 1961", "2024-09-30", "Annual", "Section 44AB", "Section 271B (0.5% turnover or ₹1.5L)"),
        StatutoryObligation("TDS_Q1", "TDS Quarterly Statement Form 26Q/24Q (Q1)", "Income Tax Act, 1961", "2024-07-31", "Quarterly", "Section 200(3)", "Section 234E (₹200/day) & Section 271H"),
        StatutoryObligation("TDS_Q2", "TDS Quarterly Statement Form 26Q/24Q (Q2)", "Income Tax Act, 1961", "2024-10-31", "Quarterly", "Section 200(3)", "Section 234E & Section 271H"),
        StatutoryObligation("TDS_Q3", "TDS Quarterly Statement Form 26Q/24Q (Q3)", "Income Tax Act, 1961", "2025-01-31", "Quarterly", "Section 200(3)", "Section 234E & Section 271H"),
        StatutoryObligation("TDS_Q4", "TDS Quarterly Statement Form 26Q/24Q (Q4)", "Income Tax Act, 1961", "2025-05-31", "Quarterly", "Section 200(3)", "Section 234E & Section 271H"),
        StatutoryObligation("GST_GSTR3B", "Monthly Summary Return Form GSTR-3B", "CGST Act, 2017", "20th of succeeding month", "Monthly", "Section 39", "Section 47 (₹50/day) & Section 50 interest"),
        StatutoryObligation("GST_GSTR1", "Outward Supplies Return Form GSTR-1", "CGST Act, 2017", "11th of succeeding month", "Monthly", "Section 37", "Section 47")
    ]

    def get_upcoming_obligations(self, entity_type: str = "COMPANY") -> List[Dict[str, Any]]:
        obligations = []
        for obl in self.STATUTORY_CALENDAR:
            if entity_type == "INDIVIDUAL" and obl.code in ["ITR_CORPORATE", "TAX_AUDIT_REPORT"]:
                continue
            obligations.append({
                "code": obl.code,
                "title": obl.title,
                "act": obl.act,
                "due_date": obl.due_date,
                "periodicity": obl.periodicity,
                "statutory_section": obl.section,
                "penalty_provision": obl.late_fee_section
            })
        return obligations

    def compute_late_filing_penalty(self, tax_payable: float, days_delayed: int, is_audited: bool = False, turnover: float = 0.0) -> Dict[str, Any]:
        """Calculates statutory interest under Section 234A and fees under 234F / 271B."""
        days_delayed = max(0, days_delayed)
        tax_payable = max(0.0, tax_payable)

        # Section 234A: Simple interest @ 1% per month or part of a month
        months_delayed = (days_delayed + 29) // 30 if days_delayed > 0 else 0
        interest_234a = round(tax_payable * 0.01 * months_delayed, 2)

        # Section 234F fee
        fee_234f = 5000.0 if days_delayed > 0 else 0.0

        # Section 271B tax audit delay penalty (0.5% of turnover capped at ₹1,50,000)
        penalty_271b = 0.0
        if is_audited and days_delayed > 0:
            penalty_271b = min(turnover * 0.005, 150000.0)

        total_statutory_penalty = interest_234a + fee_234f + penalty_271b

        return {
            "days_delayed": days_delayed,
            "months_delayed_statutory": months_delayed,
            "interest_234a": interest_234a,
            "late_fee_234f": fee_234f,
            "audit_penalty_271b": penalty_271b,
            "total_liability": round(total_statutory_penalty, 2)
        }
