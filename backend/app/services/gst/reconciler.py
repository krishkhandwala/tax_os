"""
Deterministic GST Reconciliation Engine.
Reconciles Purchase Register (Books) against GSTR-2B auto-drafted ITC.
Enforces Section 16(2)(aa) matching conditions and Section 17(5) blocked credit identification.
"""

from typing import List, Dict, Any, Tuple
import uuid
import re
from app.schemas.gst import (
    GSTInvoiceDTO,
    GSTReconciliationRequest,
    GSTReconciliationResponse,
    ReconciledPair
)

def normalize_invoice_no(inv_no: str) -> str:
    # Standardize invoice numbers: uppercase, strip leading zeros and special symbols
    cleaned = re.sub(r'[^A-Za-z0-9]', '', inv_no.upper()).lstrip('0')
    return cleaned or inv_no.strip().upper()

def reconcile_gst_invoices(req: GSTReconciliationRequest) -> GSTReconciliationResponse:
    rec_id = str(uuid.uuid4())
    tolerance = req.tolerance_amount
    
    # Index GSTR-2B by (supplier_gstin, normalized_invoice_no)
    map_2b: Dict[str, GSTInvoiceDTO] = {}
    for inv in req.invoices_2b:
        key = f"{inv.supplier_gstin.upper()}_{normalize_invoice_no(inv.invoice_number)}"
        map_2b[key] = inv

    reconciliation_pairs: List[ReconciledPair] = []
    
    matched_count = 0
    mismatched_count = 0
    in_books_only_count = 0
    in_2b_only_count = 0
    
    total_books_itc = 0.0
    total_2b_itc = 0.0
    eligible_itc_claimable = 0.0
    blocked_itc_identified = 0.0
    
    matched_2b_keys = set()
    
    # 1. Iterate through Purchase Register (Books)
    for b_inv in req.invoices_books:
        b_itc = round(b_inv.igst_amount + b_inv.cgst_amount + b_inv.sgst_amount, 2)
        total_books_itc += b_itc
        
        key = f"{b_inv.supplier_gstin.upper()}_{normalize_invoice_no(b_inv.invoice_number)}"
        inv_2b = map_2b.get(key)
        
        # Check Section 17(5) blocked credit
        is_blocked = (b_inv.itc_eligibility in ["INELIGIBLE", "BLOCKED_17_5"])
        
        if inv_2b:
            matched_2b_keys.add(key)
            g_itc = round(inv_2b.igst_amount + inv_2b.cgst_amount + inv_2b.sgst_amount, 2)
            variance = round(b_itc - g_itc, 2)
            
            if is_blocked:
                status = "BLOCKED_17_5"
                action = "DO_NOT_CLAIM_IN_3B"
                rationale = "Invoice matches GSTR-2B but falls under Section 17(5) blocked credit (e.g. food/motor vehicle)."
                blocked_itc_identified += g_itc
            elif abs(variance) == 0.0:
                status = "MATCHED_EXACT"
                action = "CLAIM_FULL_ITC"
                rationale = "Exact match between Books and GSTR-2B. 100% eligible under Section 16(2)(aa)."
                matched_count += 1
                eligible_itc_claimable += g_itc
            elif abs(variance) <= tolerance:
                status = "MATCHED_WITH_TOLERANCE"
                action = "CLAIM_2B_ITC"
                rationale = f"Minor rounding variance of Rs {abs(variance):,.2f} within permitted tolerance. Claim Rs {g_itc:,.2f} as per 2B."
                matched_count += 1
                eligible_itc_claimable += g_itc
            else:
                status = "VALUE_MISMATCH"
                action = "INVESTIGATE_VARIANCE"
                rationale = f"Tax mismatch of Rs {abs(variance):,.2f}. Books: Rs {b_itc:,.2f}, 2B: Rs {g_itc:,.2f}. Supplier may have entered wrong rate."
                mismatched_count += 1
                eligible_itc_claimable += min(b_itc, g_itc)
                
            reconciliation_pairs.append(ReconciledPair(
                invoice_number=b_inv.invoice_number,
                supplier_gstin=b_inv.supplier_gstin,
                supplier_name=b_inv.supplier_name,
                books_value=b_itc,
                gstr2b_value=g_itc,
                variance=variance,
                status=status,
                itc_action=action,
                legal_rationale=rationale
            ))
        else:
            # Invoice in books but missing in GSTR-2B
            in_books_only_count += 1
            reconciliation_pairs.append(ReconciledPair(
                invoice_number=b_inv.invoice_number,
                supplier_gstin=b_inv.supplier_gstin,
                supplier_name=b_inv.supplier_name,
                books_value=b_itc,
                gstr2b_value=0.0,
                variance=b_itc,
                status="IN_BOOKS_ONLY",
                itc_action="HOLD_ITC_FOLLOW_UP_VENDOR",
                legal_rationale="Supplier has not furnished invoice in GSTR-1. ITC prohibited under Section 16(2)(aa) & Rule 36(4)."
            ))

    # 2. Iterate through unclaimed GSTR-2B invoices (in 2B but not in Books)
    for g_inv in req.invoices_2b:
        g_itc = round(g_inv.igst_amount + g_inv.cgst_amount + g_inv.sgst_amount, 2)
        total_2b_itc += g_itc
        
        key = f"{g_inv.supplier_gstin.upper()}_{normalize_invoice_no(g_inv.invoice_number)}"
        if key not in matched_2b_keys:
            in_2b_only_count += 1
            reconciliation_pairs.append(ReconciledPair(
                invoice_number=g_inv.invoice_number,
                supplier_gstin=g_inv.supplier_gstin,
                supplier_name=g_inv.supplier_name,
                books_value=0.0,
                gstr2b_value=g_itc,
                variance=-g_itc,
                status="IN_2B_ONLY",
                itc_action="ACCOUNT_IN_BOOKS",
                legal_rationale="Available in GSTR-2B but unrecorded in purchase register. Verify if invoice was received."
            ))

    return GSTReconciliationResponse(
        id=rec_id,
        tax_period=req.tax_period,
        total_books_invoices=len(req.invoices_books),
        total_2b_invoices=len(req.invoices_2b),
        matched_count=matched_count,
        mismatched_count=mismatched_count,
        in_books_only_count=in_books_only_count,
        in_2b_only_count=in_2b_only_count,
        total_books_itc=round(total_books_itc, 2),
        total_2b_itc=round(total_2b_itc, 2),
        eligible_itc_claimable=round(eligible_itc_claimable, 2),
        ineligible_or_blocked_itc=round(blocked_itc_identified, 2),
        reconciliation_pairs=reconciliation_pairs
    )
