"""
TaxOS CA Firm Workbench Service
Built specifically around how an Indian Chartered Accountant firm operates:
1. Multi-client workspace management (persisted in backend/data/ca_clients.json)
2. Fuzzy Tally-vs-GSTR-2B invoice matching (handles prefix/slash variations & rounding)
3. Integrated 3-in-1 Purchase Register Audit:
   - GST ITC Matching u/s 16(2)(aa) (Matched, Variance, Missing in 2B, Missing in Books)
   - MSME Section 43B(h) 45-Day Payment Disallowance Screening
   - TDS Section 40(a)(ia) / 194C / 194J / 194-I Missing Deduction Screening
4. Vendor-grouped 1-click Follow-up Email / WhatsApp drafts
5. Styled 5-Sheet Excel Audit Working Paper (.xlsx) Exporter + Sample Tally/GSTN Generators
"""

import io
import json
import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from backend.app.services.reconciliation.excel_parser import (
    normalize_invoice_number,
    extract_invoice_tail
)
from backend.app.services.reconciliation.india_compliance_validators import (
    validate_gstin,
    validate_place_of_supply,
    check_blocked_itc_17_5
)
from backend.retrieval.graph_self_rag import GraphAugmentedSelfRAG
from backend.knowledge_graph.graph import TemporalKnowledgeGraph

_SHARED_KG = TemporalKnowledgeGraph(enable_kuzu=False)
_GRAPH_SELFRAG = GraphAugmentedSelfRAG(graph=_SHARED_KG)
try:
    from backend.app.services.reconciliation.finance_reconciler import (
        SAMPLE_PURCHASE_REGISTER,
        SAMPLE_GSTR_2B
    )
except ImportError:
    from app.services.reconciliation.finance_reconciler import (
        SAMPLE_PURCHASE_REGISTER,
        SAMPLE_GSTR_2B
    )


CLIENTS_DB_PATH = "backend/data/ca_clients.json"
WORKBENCH_CACHE: Dict[str, Dict[str, Any]] = {}

DEFAULT_CA_CLIENTS = [
    {
        "client_id": "CLI-APEX-001",
        "name": "Apex Precision Engineering LLP",
        "gstin": "27AAACA9988D1Z5",
        "pan": "AAACA9988D",
        "entity_type": "LLP (Manufacturing)",
        "tax_rate": 0.30,
        "filing_period": "Sep 2024 (FY 2024-25)"
    },
    {
        "client_id": "CLI-NEXA-002",
        "name": "NexaCloud Technologies Pvt Ltd",
        "gstin": "29AABCN1234F1Z2",
        "pan": "AABCN1234F",
        "entity_type": "Private Limited (SaaS)",
        "tax_rate": 0.25168,
        "filing_period": "Sep 2024 (FY 2024-25)"
    },
    {
        "client_id": "CLI-BHARAT-003",
        "name": "Bharat Hardware & Tools Distributors",
        "gstin": "07AAACB5566G1Z9",
        "pan": "AAACB5566G",
        "entity_type": "Trading Firm",
        "tax_rate": 0.30,
        "filing_period": "Sep 2024 (FY 2024-25)"
    }
]


def load_ca_clients() -> List[Dict[str, Any]]:
    os.makedirs(os.path.dirname(CLIENTS_DB_PATH), exist_ok=True)
    if not os.path.exists(CLIENTS_DB_PATH):
        with open(CLIENTS_DB_PATH, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CA_CLIENTS, f, indent=2)
        return DEFAULT_CA_CLIENTS
    with open(CLIENTS_DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def add_ca_client(name: str, gstin: str, pan: str, entity_type: str = "Private Limited", tax_rate: float = 0.25168) -> Dict[str, Any]:
    clients = load_ca_clients()
    slug = re.sub(r"[^A-Z0-9]", "", name.upper())[:6] or "CLIENT"
    new_client = {
        "client_id": f"CLI-{slug}-{len(clients)+1:03d}",
        "name": name.strip(),
        "gstin": gstin.strip().upper(),
        "pan": pan.strip().upper(),
        "entity_type": entity_type,
        "tax_rate": tax_rate,
        "filing_period": "FY 2024-25"
    }
    clients.append(new_client)
    with open(CLIENTS_DB_PATH, "w", encoding="utf-8") as f:
        json.dump(clients, f, indent=2)
    return new_client


def _detect_tds_risk(inv: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Infers TDS & cross-statute RCM obligations via HippoRAG Knowledge Graph + Self-RAG."""
    taxable = float(inv.get("taxable_value", 0.0))
    tds_ded = float(inv.get("tds_deducted", 0.0))
    if tds_ded > 0 or taxable < 30000.0:
        return None

    res = _GRAPH_SELFRAG.infer_invoice_compliance(
        supplier_name=inv.get("supplier_name", ""),
        description=inv.get("description", ""),
        taxable_value=taxable,
        tds_deducted=tds_ded
    )
    tds_inf = res.get("tds_inference")
    if not tds_inf or tds_inf["status"] != "MISSING_TDS_RISK":
        return None

    return {
        "invoice_number": inv["invoice_number"],
        "supplier_name": inv.get("supplier_name", ""),
        "supplier_gstin": inv.get("supplier_gstin", ""),
        "description": inv.get("description") or inv.get("supplier_name", ""),
        "taxable_value": taxable,
        "tds_deducted": 0.0,
        "expected_tds": tds_inf["expected_tds"],
        "applicable_section": tds_inf["applicable_section"],
        "disallowance_40a_ia": tds_inf["disallowance_40a_ia"],
        "graph_path": tds_inf.get("graph_path", []),
        "self_rag_tokens": tds_inf.get("self_rag_tokens", {}),
        "note": tds_inf["note"]
    }


def _detect_msme_43bh_risk(inv: Dict[str, Any], as_of_date: str = "2024-11-20") -> Optional[Dict[str, Any]]:
    """Evaluates MSME Section 43B(h) & Trader OM 2021 exceptions via Knowledge Graph + Self-RAG."""
    if not inv.get("is_msme"):
        return None
    inv_date_str = inv.get("invoice_date") or "2024-09-01"
    pay_date_str = inv.get("payment_date")
    try:
        inv_dt = datetime.strptime(inv_date_str, "%Y-%m-%d")
        end_dt = datetime.strptime(pay_date_str, "%Y-%m-%d") if pay_date_str else datetime.strptime(as_of_date, "%Y-%m-%d")
        days_taken = (end_dt - inv_dt).days
    except Exception:
        return None

    amt = float(inv.get("total_value") or inv.get("taxable_value", 0.0))
    res = _GRAPH_SELFRAG.infer_invoice_compliance(
        supplier_name=inv.get("supplier_name", ""),
        description=inv.get("description", ""),
        taxable_value=amt,
        is_msme=True,
        days_outstanding=days_taken
    )
    msme_inf = res.get("msme_inference")
    if not msme_inf:
        return None

    return {
        "invoice_number": inv["invoice_number"],
        "supplier_name": inv.get("supplier_name", ""),
        "invoice_date": inv_date_str,
        "payment_date": pay_date_str or "UNPAID",
        "days_outstanding": days_taken,
        "payable_amount": amt,
        "status": msme_inf["status"],
        "tax_add_back_30pct": msme_inf["tax_add_back_30pct"],
        "graph_path": msme_inf.get("graph_path", []),
        "self_rag_tokens": msme_inf.get("self_rag_tokens", {}),
        "note": msme_inf["note"]
    }


def run_ca_purchase_audit(
    client_id: str,
    books_invoices: Optional[List[Dict[str, Any]]] = None,
    twob_invoices: Optional[List[Dict[str, Any]]] = None,
    tolerance: float = 10.0,
    as_of_date: str = "2024-11-20"
) -> Dict[str, Any]:
    """
    Runs full fuzzy GST 2B vs Purchase Register reconciliation + MSME 43B(h) + TDS 40(a)(ia) scan,
    plus generates vendor-grouped follow-up communications and caches result for Excel export.
    """
    clients = load_ca_clients()
    client = next((c for c in clients if c["client_id"] == client_id), clients[0])

    books = books_invoices if books_invoices is not None else SAMPLE_PURCHASE_REGISTER
    twob = twob_invoices if twob_invoices is not None else SAMPLE_GSTR_2B

    # Index 2B by (GSTIN + normalized invoice) AND secondary (GSTIN + tail digits) for fuzzy Tally matching
    twob_matched_indices = set()
    twob_exact_idx: Dict[str, int] = {}
    twob_fuzzy_idx: Dict[str, int] = {}

    for idx, t in enumerate(twob):
        gstin = (t.get("supplier_gstin") or "").upper().strip()
        norm_no = normalize_invoice_number(t.get("invoice_number", ""))
        tail_no = extract_invoice_tail(t.get("invoice_number", ""))
        twob_exact_idx[f"{gstin}::{norm_no}"] = idx
        twob_exact_idx.setdefault(f"INV::{norm_no}", idx)
        if gstin and tail_no:
            twob_fuzzy_idx.setdefault(f"{gstin}::{tail_no}", idx)

    matched = []
    mismatched = []
    missing_in_2b = []
    missing_in_books = []
    msme_flags = []
    tds_flags = []
    compliance_flags = []

    total_books_itc = 0.0
    eligible_itc = 0.0
    blocked_itc = 0.0

    for b in books:
        b_inv_no = b.get("invoice_number", "")
        b_gstin = (b.get("supplier_gstin") or "").upper().strip()
        b_tax = float(b.get("gst_amount", 0.0))
        b_taxable = float(b.get("taxable_value", 0.0))
        total_books_itc += b_tax

        # Run India Compliance Open-Source Validators (GSTIN Mod-36, Place of Supply, Sec 17(5))
        if b_gstin:
            g_check = validate_gstin(b_gstin)
            if not g_check["valid"]:
                compliance_flags.append({
                    "invoice_number": b_inv_no,
                    "supplier_name": b.get("supplier_name", ""),
                    "issue_type": "INVALID_GSTIN_CHECKSUM",
                    "severity": "HIGH",
                    "note": g_check["error"]
                })
            pos_check = validate_place_of_supply(
                client_gstin=client.get("gstin", ""),
                supplier_gstin=b_gstin,
                igst=float(b.get("igst", 0.0)),
                cgst=float(b.get("cgst", 0.0)),
                sgst=float(b.get("sgst", 0.0))
            )
            if pos_check:
                compliance_flags.append({
                    "invoice_number": b_inv_no,
                    "supplier_name": b.get("supplier_name", ""),
                    **pos_check
                })
        blk_check = check_blocked_itc_17_5(b.get("description", ""), b.get("supplier_name", ""))
        if blk_check:
            compliance_flags.append({
                "invoice_number": b_inv_no,
                "supplier_name": b.get("supplier_name", ""),
                **blk_check
            })

        # Run MSME & TDS checks on every purchase row
        msme_hit = _detect_msme_43bh_risk(b, as_of_date=as_of_date)
        if msme_hit:
            msme_flags.append(msme_hit)
        tds_hit = _detect_tds_risk(b)
        if tds_hit:
            tds_flags.append(tds_hit)

        norm_b = normalize_invoice_number(b_inv_no)
        tail_b = extract_invoice_tail(b_inv_no)

        t_idx = twob_exact_idx.get(f"{b_gstin}::{norm_b}")
        match_method = "EXACT_GSTIN_INV"
        if t_idx is None:
            t_idx = twob_fuzzy_idx.get(f"{b_gstin}::{tail_b}")
            match_method = "FUZZY_INVOICE_NORMALIZED"
        if t_idx is None:
            t_idx = twob_exact_idx.get(f"INV::{norm_b}")
            match_method = "INVOICE_ONLY_CHECK_GSTIN"

        if t_idx is not None and t_idx not in twob_matched_indices:
            twob_matched_indices.add(t_idx)
            t = twob[t_idx]
            t_tax = float(t.get("gst_amount", 0.0))
            t_taxable = float(t.get("taxable_value", 0.0))
            variance = round(b_tax - t_tax, 2)

            if abs(variance) <= tolerance:
                matched.append({
                    "invoice_number": b_inv_no,
                    "twob_invoice_number": t.get("invoice_number", b_inv_no),
                    "invoice_date": b.get("invoice_date", ""),
                    "supplier_name": b.get("supplier_name", ""),
                    "supplier_gstin": b_gstin,
                    "books_taxable": b_taxable,
                    "books_tax": b_tax,
                    "twob_tax": t_tax,
                    "variance": round(variance, 2),
                    "match_method": "ROUNDING_WITHIN_TOLERANCE" if abs(variance) > 0 else match_method,
                    "status": "MATCHED",
                    "action": "CLAIM_IN_GSTR_3B"
                })
                eligible_itc += t_tax
            else:
                mismatched.append({
                    "invoice_number": b_inv_no,
                    "twob_invoice_number": t.get("invoice_number", b_inv_no),
                    "invoice_date": b.get("invoice_date", ""),
                    "supplier_name": b.get("supplier_name", ""),
                    "supplier_gstin": b_gstin,
                    "books_taxable": b_taxable,
                    "books_tax": b_tax,
                    "twob_tax": t_tax,
                    "variance": round(abs(variance), 2),
                    "status": "TAX_VARIANCE",
                    "action": f"RESTRICT_ITC_TO_₹{t_tax:,.0f}",
                    "statutory_note": f"Books ₹{b_tax:,.0f} vs 2B ₹{t_tax:,.0f}. Claim lower figure u/s 16(2)(aa) to avoid Sec 73 notice."
                })
                eligible_itc += min(b_tax, t_tax)
                blocked_itc += max(0.0, b_tax - t_tax)
        else:
            missing_in_2b.append({
                "invoice_number": b_inv_no,
                "invoice_date": b.get("invoice_date", ""),
                "supplier_name": b.get("supplier_name", ""),
                "supplier_gstin": b_gstin,
                "books_taxable": b_taxable,
                "books_tax": b_tax,
                "twob_tax": 0.0,
                "variance": b_tax,
                "status": "MISSING_IN_GSTR_2B",
                "action": "HOLD_PAYMENT_FOLLOWUP_VENDOR",
                "statutory_note": "Supplier has not filed GSTR-1. Blocked u/s 16(2)(aa)."
            })
            blocked_itc += b_tax

    # Find invoices present in GSTR-2B but missing in client's Purchase Register!
    for idx, t in enumerate(twob):
        if idx not in twob_matched_indices:
            missing_in_books.append({
                "invoice_number": t.get("invoice_number", ""),
                "invoice_date": t.get("invoice_date", ""),
                "supplier_name": t.get("supplier_name", ""),
                "supplier_gstin": t.get("supplier_gstin", ""),
                "twob_taxable": float(t.get("taxable_value", 0.0)),
                "twob_tax": float(t.get("gst_amount", 0.0)),
                "status": "MISSING_IN_BOOKS",
                "action": "VERIFY_AND_BOOK_IN_TALLY",
                "statutory_note": "Supplier reported in GSTR-1, but invoice not found in client's Purchase Register."
            })

    # Group missing/mismatched by vendor for 1-click CA follow-up emails
    vendor_followups: Dict[str, Dict[str, Any]] = {}
    for row in missing_in_2b + mismatched:
        v_key = row.get("supplier_gstin") or row.get("supplier_name")
        if v_key not in vendor_followups:
            vendor_followups[v_key] = {
                "supplier_name": row["supplier_name"],
                "supplier_gstin": row["supplier_gstin"],
                "total_at_risk_gst": 0.0,
                "invoices": []
            }
        vendor_followups[v_key]["total_at_risk_gst"] += float(row["variance"])
        vendor_followups[v_key]["invoices"].append(row)

    followup_drafts = []
    for v in vendor_followups.values():
        inv_lines = "\n".join([
            f"  - Invoice No: {r['invoice_number']} | Date: {r.get('invoice_date', '')} | Issue: {r['status']} | GST at Risk: Rs {r['variance']:,.2f}"
            for r in v["invoices"]
        ])
        draft_text = (
            f"Subject: Urgent GSTR-1 Filing / Amendment Required (GSTIN: {v['supplier_gstin']}) — {client['name']}\n\n"
            f"Dear {v['supplier_name']} Accounts Team,\n\n"
            f"While reconciling our client {client['name']} (GSTIN: {client['gstin']}) Purchase Register against Form GSTR-2B, "
            f"the following invoice(s) totaling Rs {v['total_at_risk_gst']:,.2f} in GST credit are either missing or mismatched in GSTR-2B:\n\n"
            f"{inv_lines}\n\n"
            f"Under Section 16(2)(aa) of the CGST Act, 2017, Input Tax Credit cannot be availed unless reflected in GSTR-2B. "
            f"Kindly file/amend your GSTR-1 immediately and share the acknowledgement so we can release the GST component.\n\n"
            f"Regards,\nTax & GST Audit Team (on behalf of {client['name']})"
        )
        followup_drafts.append({
            "supplier_name": v["supplier_name"],
            "supplier_gstin": v["supplier_gstin"],
            "invoice_count": len(v["invoices"]),
            "total_at_risk_gst": round(v["total_at_risk_gst"], 2),
            "email_draft": draft_text
        })

    result = {
        "client": client,
        "summary": {
            "total_books_invoices": len(books),
            "total_2b_invoices": len(twob),
            "matched_count": len(matched),
            "mismatched_count": len(mismatched),
            "missing_in_2b_count": len(missing_in_2b),
            "missing_in_books_count": len(missing_in_books),
            "total_books_itc": round(total_books_itc, 2),
            "eligible_itc_claimable": round(eligible_itc, 2),
            "blocked_or_at_risk_itc": round(blocked_itc, 2),
            "msme_43bh_flag_count": len(msme_flags),
            "msme_disallowed_amount": round(sum(m["payable_amount"] for m in msme_flags if m["status"] == "DISALLOWED_OVER_45_DAYS"), 2),
            "tds_risk_flag_count": len(tds_flags),
            "tds_40a_ia_disallowance": round(sum(t["disallowance_40a_ia"] for t in tds_flags), 2),
            "compliance_validation_flag_count": len(compliance_flags)
        },
        "matched": matched,
        "mismatched": mismatched,
        "missing_in_2b": missing_in_2b,
        "missing_in_books": missing_in_books,
        "msme_43bh_flags": msme_flags,
        "tds_risk_flags": tds_flags,
        "compliance_validation_flags": compliance_flags,
        "vendor_followups": followup_drafts
    }

    WORKBENCH_CACHE[client["client_id"]] = result
    return result


def generate_working_paper_xlsx(audit_result: Dict[str, Any]) -> bytes:
    """Generates a clean, Partner-ready 5-tab Excel Audit Working Paper (.xlsx)."""
    wb = openpyxl.Workbook()

    navy_fill = PatternFill(start_color="1C1E5D", end_color="1C1E5D", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=10)
    title_font = Font(color="1C1E5D", bold=True, size=14)
    bold_font = Font(bold=True, size=10)
    red_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
    amber_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
    green_fill = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1")
    )

    def style_table(ws, headers: List[str], rows: List[List[Any]], status_col: Optional[int] = None):
        ws.append(headers)
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = navy_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for r in rows:
            ws.append(r)
            curr_row = ws.max_row
            for c_idx in range(1, len(headers) + 1):
                c = ws.cell(row=curr_row, column=c_idx)
                c.border = thin_border
                if isinstance(c.value, (int, float)) and c_idx >= 4:
                    c.number_format = "#,##0.00"
            if status_col is not None:
                st = str(ws.cell(row=curr_row, column=status_col).value or "")
                fill = green_fill if "MATCHED" in st else (red_fill if "MISSING" in st or "DISALLOWED" in st else amber_fill)
                ws.cell(row=curr_row, column=status_col).fill = fill
                ws.cell(row=curr_row, column=status_col).font = bold_font

        for col in ws.columns:
            max_len = max((len(str(cell.value or "")) for cell in col), default=12)
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 42)

    # TAB 1: Executive Summary
    ws1 = wb.active
    ws1.title = "Executive Summary"
    client = audit_result["client"]
    s = audit_result["summary"]
    ws1["A1"] = f"TaxOS CA Audit Working Paper — {client['name']}"
    ws1["A1"].font = title_font
    ws1["A2"] = f"GSTIN: {client['gstin']}  |  PAN: {client['pan']}  |  Period: {client['filing_period']}"
    ws1.append([])

    summary_rows = [
        ["Total Invoices in Purchase Register (Books)", s["total_books_invoices"], ""],
        ["Total Invoices in GSTR-2B (GST Portal)", s["total_2b_invoices"], ""],
        ["Fully Matched Invoices (Safe for GSTR-3B)", s["matched_count"], "Section 16(2)(aa) Satisfied"],
        ["Tax Value Variance Invoices", s["mismatched_count"], "Restrict ITC to lower figure"],
        ["Missing in GSTR-2B (Supplier Default)", s["missing_in_2b_count"], "Hold GST payment & send notice"],
        ["Missing in Books (2B Only)", s["missing_in_books_count"], "Verify and book in Tally"],
        ["Total Books ITC Claimed (INR)", s["total_books_itc"], ""],
        ["Net Eligible ITC to Claim in GSTR-3B (INR)", s["eligible_itc_claimable"], ""],
        ["Blocked / At-Risk ITC (INR)", s["blocked_or_at_risk_itc"], "Section 16(2)(aa) Block"],
        ["MSME Section 43B(h) Overdue Flags", s["msme_43bh_flag_count"], f"Disallowed Base: Rs {s['msme_disallowed_amount']:,.2f}"],
        ["Missing TDS Section 40(a)(ia) Flags", s["tds_risk_flag_count"], f"30% Disallowance Risk: Rs {s['tds_40a_ia_disallowance']:,.2f}"]
    ]
    ws1.append(["Audit Metric", "Value / Amount", "Statutory Note"])
    for c_idx in range(1, 4):
        ws1.cell(row=4, column=c_idx).fill = navy_fill
        ws1.cell(row=4, column=c_idx).font = header_font
    for row in summary_rows:
        ws1.append(row)
        if isinstance(row[1], float):
            ws1.cell(row=ws1.max_row, column=2).number_format = "#,##0.00"
    ws1.column_dimensions["A"].width = 45
    ws1.column_dimensions["B"].width = 22
    ws1.column_dimensions["C"].width = 42

    # TAB 2: Action Required (Variances & Missing in 2B)
    ws2 = wb.create_sheet("Action Required (2B)")
    action_rows = [
        [r["invoice_number"], r.get("invoice_date", ""), r["supplier_gstin"], r["supplier_name"], r["books_tax"], r["twob_tax"], r["variance"], r["status"], r["action"]]
        for r in (audit_result["missing_in_2b"] + audit_result["mismatched"])
    ]
    style_table(ws2, ["Invoice No", "Date", "Supplier GSTIN", "Supplier Name", "Books GST", "2B GST", "Variance", "Status", "Recommended Action"], action_rows, status_col=8)

    # TAB 3: Matched (Safe ITC)
    ws3 = wb.create_sheet("Matched (Safe ITC)")
    matched_rows = [
        [r["invoice_number"], r.get("invoice_date", ""), r["supplier_gstin"], r["supplier_name"], r["books_taxable"], r["books_tax"], r["twob_tax"], r["variance"], r["match_method"]]
        for r in audit_result["matched"]
    ]
    style_table(ws3, ["Invoice No", "Date", "Supplier GSTIN", "Supplier Name", "Taxable Value", "Books GST", "2B GST", "Diff", "Match Type"], matched_rows, status_col=9)

    # TAB 4: Missing in Books (2B Only)
    ws4 = wb.create_sheet("Missing in Books")
    mib_rows = [
        [r["invoice_number"], r.get("invoice_date", ""), r["supplier_gstin"], r["supplier_name"], r["twob_taxable"], r["twob_tax"], r["status"], r["action"]]
        for r in audit_result["missing_in_books"]
    ]
    style_table(ws4, ["2B Invoice No", "Date", "Supplier GSTIN", "Supplier Name", "2B Taxable", "2B GST", "Status", "Action"], mib_rows, status_col=7)

    # TAB 5: MSME 43B(h) & TDS 40(a)(ia)
    ws5 = wb.create_sheet("MSME 43B(h) & TDS")
    risk_rows = []
    for m in audit_result["msme_43bh_flags"]:
        risk_rows.append(["MSME Sec 43B(h)", m["invoice_number"], m["supplier_name"], m["payable_amount"], f"{m['days_outstanding']} days", m["status"], m["note"]])
    for t in audit_result["tds_risk_flags"]:
        risk_rows.append(["TDS Sec 40(a)(ia)", t["invoice_number"], t["supplier_name"], t["taxable_value"], f"Expected TDS: Rs {t['expected_tds']:,.0f}", t["applicable_section"], t["note"]])
    style_table(ws5, ["Audit Head", "Invoice No", "Vendor Name", "Amount (INR)", "Metric", "Status / Section", "Audit Finding"], risk_rows, status_col=6)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def generate_sample_purchase_xlsx() -> bytes:
    """Generates a realistic Tally-exported Purchase Register .xlsx for instant CA testing."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Purchase Register"
    # Realistic Tally-style title lines before header row (tests smart header auto-detection!)
    ws.append(["Apex Precision Engineering LLP - Purchase Register"])
    ws.append(["Period: 01-Sep-2024 to 30-Sep-2024"])
    ws.append([])
    ws.append(["Invoice No", "Invoice Date", "Supplier GSTIN", "Supplier Name", "Description", "Taxable Value", "IGST", "CGST", "SGST", "Total Tax", "Invoice Value", "Is MSME", "Payment Date", "TDS Deducted"])

    rows = [
        ["INV/24-25/001", "2024-09-04", "27AAACB1234D1Z5", "Bosch Power Tools India", "Industrial Drill Kits", 450000, 0, 40500, 40500, 81000, 531000, "Yes", "2024-09-18", 0],
        ["INV/24-25/002", "2024-09-10", "27AAACS9988D1Z9", "Stanley Black & Decker", "Tooling Consumables", 320000, 57600, 0, 0, 57600, 377600, "No", "2024-10-12", 0],
        ["INV/24-25/003", "2024-09-14", "27AAACK4433P1Z1", "Kirloskar Micro Precision", "Precision Pump Spares (MSME)", 200000, 0, 18000, 18000, 36000, 236000, "Yes", "", 0],
        ["INV/24-25/004", "2024-09-18", "07AABCT9921M1Z8", "Shardul Legal & Advisory LLP", "Corporate Legal Retainer", 150000, 27000, 0, 0, 27000, 177000, "No", "2024-09-28", 0],
        ["INV/24-25/005", "2024-09-22", "29AAACE1029L1ZW", "Godrej Interio Commercial", "Factory Workstation Setup", 240000, 0, 21600, 21600, 43200, 283200, "No", "2024-10-05", 0]
    ]
    for r in rows:
        ws.append(r)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def generate_sample_gstr2b_json() -> bytes:
    """Generates a realistic Official GST Portal GSTR-2B JSON matching/mismatching the sample Excel."""
    payload = {
        "data": {
            "rtnprd": "092024",
            "gstin": "27AAACA9988D1Z5",
            "docdata": {
                "b2b": [
                    {
                        "ctin": "27AAACB1234D1Z5",
                        "trdnm": "BOSCH POWER TOOLS INDIA LTD",
                        "inv": [{"inum": "001", "dt": "04-09-2024", "val": 531000, "txval": 450000, "igst": 0, "cgst": 40500, "sgst": 40500, "itcavl": "Y"}]
                    },
                    {
                        "ctin": "27AAACS9988D1Z9",
                        "trdnm": "STANLEY BLACK & DECKER INDIA",
                        "inv": [{"inum": "INV/24-25/002", "dt": "10-09-2024", "val": 354000, "txval": 300000, "igst": 54000, "cgst": 0, "sgst": 0, "itcavl": "Y"}]
                    },
                    {
                        "ctin": "07AABCT9921M1Z8",
                        "trdnm": "SHARDUL LEGAL & ADVISORY LLP",
                        "inv": [{"inum": "INV/24-25/004", "dt": "18-09-2024", "val": 177000, "txval": 150000, "igst": 27000, "cgst": 0, "sgst": 0, "itcavl": "Y"}]
                    },
                    {
                        "ctin": "29AAACE1029L1ZW",
                        "trdnm": "GODREJ INTERIO",
                        "inv": [{"inum": "INV/24-25/005", "dt": "22-09-2024", "val": 283200, "txval": 240000, "igst": 0, "cgst": 21600, "sgst": 21600, "itcavl": "Y"}]
                    },
                    {
                        "ctin": "27AAACA1122B1Z1",
                        "trdnm": "AIRTEL BUSINESS BROADBAND",
                        "inv": [{"inum": "AIR-SEP-994", "dt": "28-09-2024", "val": 11800, "txval": 10000, "igst": 0, "cgst": 900, "sgst": 900, "itcavl": "Y"}]
                    }
                ]
            }
        }
    }
    return json.dumps(payload, indent=2).encode("utf-8")
