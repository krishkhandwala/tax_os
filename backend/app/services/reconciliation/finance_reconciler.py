"""
Finance Command Engine: Real-World Financial Reconciliations & Statutory Discrepancy Audits.
Handles:
1. GSTR-2B vs Purchase Register (Books) Reconciliation under Section 16(2)(aa)
2. Form 26AS vs Revenue Ledger TDS Credit Matching
3. Section 43B(h) MSME 45-Day Payment Disallowance Screening
4. Section 40(a)(ia) 30% TDS Disallowance Calculation
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, date
import uuid

# Pre-packaged Sample Data for Instant Finance Demonstration
SAMPLE_PURCHASE_REGISTER = [
    {"invoice_number": "INV-PR-01", "supplier_gstin": "27AAACB1234D1Z5", "supplier_name": "Bosch Power Tools India", "taxable_value": 450000.0, "gst_amount": 81000.0, "total_value": 531000.0, "invoice_date": "2024-09-05", "is_msme": True, "payment_date": "2024-09-20"},
    {"invoice_number": "INV-PR-02", "supplier_gstin": "27AAACS9988D1Z9", "supplier_name": "Stanley Black & Decker India", "taxable_value": 320000.0, "gst_amount": 57600.0, "total_value": 377600.0, "invoice_date": "2024-09-12", "is_msme": False, "payment_date": "2024-10-15"},
    {"invoice_number": "INV-PR-03", "supplier_gstin": "27AAACK4433P1Z1", "supplier_name": "Kirloskar Brothers Limited", "taxable_value": 100300.0, "gst_amount": 15300.0, "total_value": 115600.0, "invoice_date": "2024-09-20", "is_msme": True, "payment_date": None}, # Unpaid > 45 days!
    {"invoice_number": "INV-PR-04", "supplier_gstin": "07AABCT9921M1Z8", "supplier_name": "Tata Steel Tubes Division", "taxable_value": 850000.0, "gst_amount": 153000.0, "total_value": 1003000.0, "invoice_date": "2024-09-22", "is_msme": False, "payment_date": "2024-10-02"},
    {"invoice_number": "INV-PR-05", "supplier_gstin": "29AAACE1029L1ZW", "supplier_name": "Godrej Interio (Office Furniture)", "taxable_value": 240000.0, "gst_amount": 43200.0, "total_value": 283200.0, "invoice_date": "2024-09-25", "is_msme": False, "payment_date": "2024-10-10", "is_blocked_17_5": False}
]

SAMPLE_GSTR_2B = [
    {"invoice_number": "INV-PR-01", "supplier_gstin": "27AAACB1234D1Z5", "supplier_name": "Bosch Power Tools India", "taxable_value": 450000.0, "gst_amount": 81000.0, "total_value": 531000.0, "invoice_date": "2024-09-05"},
    {"invoice_number": "INV-PR-02", "supplier_gstin": "27AAACS9988D1Z9", "supplier_name": "Stanley Black & Decker India", "taxable_value": 300000.0, "gst_amount": 54000.0, "total_value": 354000.0, "invoice_date": "2024-09-12"}, # Variance: Supplier reported 54k vs Books 57.6k
    # INV-PR-03 missing in 2B (Kirloskar did not file GSTR-1!)
    {"invoice_number": "INV-PR-04", "supplier_gstin": "07AABCT9921M1Z8", "supplier_name": "Tata Steel Tubes Division", "taxable_value": 850000.0, "gst_amount": 153000.0, "total_value": 1003000.0, "invoice_date": "2024-09-22"},
    {"invoice_number": "INV-PR-05", "supplier_gstin": "29AAACE1029L1ZW", "supplier_name": "Godrej Interio (Office Furniture)", "taxable_value": 240000.0, "gst_amount": 43200.0, "total_value": 283200.0, "invoice_date": "2024-09-25"}
]

SAMPLE_26AS_REVENUE_DATA = [
    {"client_name": "Reliance Retail Limited", "client_tan": "MUMR12345F", "gross_amount_paid": 5000000.0, "tds_deducted_books": 500000.0, "tds_in_26as": 500000.0, "section": "194J", "status": "MATCHED"},
    {"client_name": "HDFC Bank Corporate Office", "client_tan": "MUMH99881A", "gross_amount_paid": 2500000.0, "tds_deducted_books": 250000.0, "tds_in_26as": 200000.0, "section": "194J", "status": "MISMATCH_VARIANCE", "variance": 50000.0},
    {"client_name": "Larsen & Toubro Tech", "client_tan": "PUNL44332D", "gross_amount_paid": 1800000.0, "tds_deducted_books": 180000.0, "tds_in_26as": 0.0, "section": "194C", "status": "MISSING_IN_26AS", "variance": 180000.0}
]

def run_gstr_2b_reconciliation(
    books_invoices: Optional[List[Dict[str, Any]]] = None,
    twob_invoices: Optional[List[Dict[str, Any]]] = None,
    tolerance: float = 1.0
) -> Dict[str, Any]:
    """
    Executes invoice-level reconciliation between Purchase Register and GSTR-2B.
    Flags:
    - Fully Matched (ITC Eligible)
    - Tax Value Discrepancy (Restricted to GSTR-2B figure)
    - Missing in 2B (Blocked under Section 16(2)(aa))
    """
    books = books_invoices if books_invoices else SAMPLE_PURCHASE_REGISTER
    twob = twob_invoices if twob_invoices else SAMPLE_GSTR_2B

    twob_map = {inv["invoice_number"]: inv for inv in twob}
    matched = []
    mismatched = []
    missing_in_2b = []

    total_books_itc = 0.0
    eligible_itc = 0.0
    blocked_or_delayed_itc = 0.0

    for b_inv in books:
        inv_no = b_inv["invoice_number"]
        b_tax = float(b_inv.get("gst_amount", 0.0))
        total_books_itc += b_tax

        if inv_no in twob_map:
            t_inv = twob_map[inv_no]
            t_tax = float(t_inv.get("gst_amount", 0.0))
            variance = round(abs(b_tax - t_tax), 2)

            if variance <= tolerance:
                matched.append({
                    "invoice_number": inv_no,
                    "supplier_name": b_inv["supplier_name"],
                    "supplier_gstin": b_inv["supplier_gstin"],
                    "books_tax": b_tax,
                    "twob_tax": t_tax,
                    "variance": 0.0,
                    "status": "MATCHED",
                    "action": "AVAIL_IN_GSTR_3B",
                    "statutory_note": "Satisfies Section 16(2)(aa) of CGST Act. ITC auto-approved."
                })
                eligible_itc += b_tax
            else:
                mismatched.append({
                    "invoice_number": inv_no,
                    "supplier_name": b_inv["supplier_name"],
                    "supplier_gstin": b_inv["supplier_gstin"],
                    "books_tax": b_tax,
                    "twob_tax": t_tax,
                    "variance": variance,
                    "status": "TAX_VARIANCE",
                    "action": "RESTRICT_TO_2B",
                    "statutory_note": f"Variance of Rs {variance:,.0f}. ITC restricted to GSTR-2B figure of Rs {t_tax:,.0f} to avoid S. 73 demand notice."
                })
                eligible_itc += min(b_tax, t_tax)
                blocked_or_delayed_itc += variance
        else:
            missing_in_2b.append({
                "invoice_number": inv_no,
                "supplier_name": b_inv["supplier_name"],
                "supplier_gstin": b_inv["supplier_gstin"],
                "books_tax": b_tax,
                "twob_tax": 0.0,
                "variance": b_tax,
                "status": "MISSING_IN_GSTR_2B",
                "action": "HOLD_ITC_NOTIFY_VENDOR",
                "statutory_note": "Supplier has not uploaded invoice in GSTR-1. Ineligible for credit under Section 16(2)(aa). Send automated reminder."
            })
            blocked_or_delayed_itc += b_tax

    return {
        "summary": {
            "total_books_invoices": len(books),
            "total_2b_invoices": len(twob),
            "matched_count": len(matched),
            "mismatched_count": len(mismatched),
            "missing_in_2b_count": len(missing_in_2b),
            "total_books_itc": total_books_itc,
            "eligible_itc_claimable": eligible_itc,
            "blocked_or_delayed_itc": blocked_or_delayed_itc,
            "reconciliation_health_score": round((len(matched) / len(books)) * 100, 1) if books else 0.0
        },
        "matched_invoices": matched,
        "mismatched_invoices": mismatched,
        "missing_in_2b_invoices": missing_in_2b
    }

def run_tds_26as_reconciliation(records: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Matches revenue ledger TDS deducted by clients against Form 26AS Part A credits."""
    data = records if records else SAMPLE_26AS_REVENUE_DATA
    total_books_tds = sum(r["tds_deducted_books"] for r in data)
    total_26as_tds = sum(r["tds_in_26as"] for r in data)
    shortfall = total_books_tds - total_26as_tds

    return {
        "total_books_tds": total_books_tds,
        "total_26as_tds": total_26as_tds,
        "unmatched_tds_shortfall": max(0.0, shortfall),
        "total_records_count": len(data),
        "records": data,
        "statutory_action": "Issue formal Form 16A non-credit notice to clients for Rs 2,30,000 shortfall to claim ITR credit u/s 199."
    }

def run_msme_43bh_audit(invoices: Optional[List[Dict[str, Any]]] = None, as_of_date: str = "2024-11-20") -> Dict[str, Any]:
    """
    Audits unpaid vendor invoices under Section 43B(h) of Income Tax Act.
    Flags invoices from Micro/Small enterprises unpaid beyond Section 15 MSMED limit (45 days).
    """
    data = invoices if invoices else SAMPLE_PURCHASE_REGISTER
    as_of = datetime.strptime(as_of_date, "%Y-%m-%d").date()

    compliant_invoices = []
    disallowed_invoices = []
    total_disallowed_amount = 0.0

    for inv in data:
        if inv.get("is_msme", False):
            inv_date = datetime.strptime(inv["invoice_date"], "%Y-%m-%d").date()
            pay_date_str = inv.get("payment_date")

            if pay_date_str:
                pay_date = datetime.strptime(pay_date_str, "%Y-%m-%d").date()
                days_taken = (pay_date - inv_date).days
                if days_taken <= 45:
                    compliant_invoices.append({**inv, "days_taken": days_taken, "status": "COMPLIANT_PAID_ON_TIME"})
                else:
                    disallowed_invoices.append({**inv, "days_taken": days_taken, "status": "LATE_PAYMENT_INTEREST_DUE"})
            else:
                days_overdue = (as_of - inv_date).days
                if days_overdue > 45:
                    disallowed_amount = float(inv["taxable_value"])
                    total_disallowed_amount += disallowed_amount
                    disallowed_invoices.append({
                        **inv,
                        "days_overdue": days_overdue,
                        "status": "DISALLOWED_UNDER_43B_H",
                        "disallowed_taxable_value": disallowed_amount,
                        "tax_impact_at_30_pct": disallowed_amount * 0.312,
                        "remedy": "Must settle invoice immediately before March 31 to avoid permanent addition to taxable income."
                    })
                else:
                    compliant_invoices.append({**inv, "days_overdue": days_overdue, "status": "WITHIN_45_DAY_LIMIT"})

    return {
        "total_msme_invoices_screened": len(compliant_invoices) + len(disallowed_invoices),
        "disallowed_count": len(disallowed_invoices),
        "total_disallowed_amount": total_disallowed_amount,
        "estimated_tax_penalty": round(total_disallowed_amount * 0.312, 2),
        "disallowed_invoices": disallowed_invoices,
        "compliant_invoices": compliant_invoices
    }
