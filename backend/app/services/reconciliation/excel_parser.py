"""
TaxOS CA-Friendly Excel, CSV, and Official GSTN GSTR-2B JSON Parser.
Handles real-world Tally/Zoho/Busy Purchase Register exports (.xlsx, .csv)
and official GST Portal GSTR-2B (.json, .xlsx, .csv) with smart header detection
and flexible column alias mapping.
"""

import csv
import io
import json
import re
from datetime import datetime, date
from typing import Any, Dict, List, Optional, Tuple
import openpyxl


def _clean_str(val: Any) -> str:
    if val is None:
        return ""
    return str(val).strip()


def _parse_float(val: Any) -> float:
    if val is None or val == "":
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace(",", "").replace("₹", "").replace("Rs.", "").replace("Rs", "").strip()
    if not s or s == "-":
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def _parse_date(val: Any) -> Optional[str]:
    if val is None or val == "":
        return None
    if isinstance(val, (datetime, date)):
        return val.strftime("%Y-%m-%d")
    s = str(val).strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d-%b-%Y", "%d-%b-%y", "%m/%d/%Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return s


def _parse_bool(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    s = _clean_str(val).lower()
    return s in ("yes", "y", "true", "1", "msme", "micro", "small")


def normalize_invoice_number(inv_no: str) -> str:
    """Normalizes invoice numbers for fuzzy Tally-vs-GSTN matching (e.g. 'INV/24-25/0042' -> 'INV24250042')."""
    return re.sub(r"[^A-Z0-9]", "", inv_no.upper().strip())


def extract_invoice_tail(inv_no: str) -> str:
    """Extracts trailing numeric/alphanumeric core (e.g. '24-25/INV/0042' -> '42') for secondary fuzzy matching."""
    m = re.search(r"(\d+)$", inv_no.strip())
    if m:
        return str(int(m.group(1)))  # strips leading zeros
    return normalize_invoice_number(inv_no)


def _read_tabular_rows(file_bytes: bytes, filename: str) -> List[List[Any]]:
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    if ext in ("xlsx", "xlsm"):
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True, read_only=True)
        ws = wb.active
        rows = [list(row) for row in ws.iter_rows(values_only=True)]
        wb.close()
        return rows
    elif ext == "csv":
        text = file_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.reader(io.StringIO(text))
        return [row for row in reader]
    else:
        raise ValueError(f"Unsupported tabular file format '.{ext}'. Please upload .xlsx or .csv.")


def _find_header_and_map(rows: List[List[Any]], alias_groups: Dict[str, List[str]]) -> Tuple[int, Dict[str, int]]:
    """
    Scans the first 15 rows (handles Tally title/company headers) to locate the true column header row,
    then maps canonical field names to column indices.
    """
    best_row_idx = 0
    best_mapping: Dict[str, int] = {}

    for r_idx, row in enumerate(rows[:15]):
        if not row:
            continue
        col_map: Dict[str, int] = {}
        normalized_cells = [re.sub(r"[^a-z0-9]+", " ", _clean_str(c).lower()).strip() for c in row]

        for canonical, aliases in alias_groups.items():
            for c_idx, cell_text in enumerate(normalized_cells):
                if not cell_text:
                    continue
                if any(cell_text == alias or alias in cell_text for alias in aliases):
                    if canonical not in col_map:
                        col_map[canonical] = c_idx
                        break

        if len(col_map) > len(best_mapping):
            best_mapping = col_map
            best_row_idx = r_idx

    return best_row_idx, best_mapping


PURCHASE_ALIAS_GROUPS = {
    "invoice_number": ["invoice no", "invoice number", "inv no", "voucher no", "bill no", "doc no", "inum"],
    "invoice_date": ["invoice date", "inv date", "voucher date", "bill date", "date", "idt"],
    "supplier_gstin": ["supplier gstin", "gstin uin", "gstin", "party gstin", "ctin", "gst no"],
    "supplier_name": ["supplier name", "party name", "vendor name", "particulars", "supplier", "vendor", "ledger"],
    "description": ["description", "narration", "item", "nature of expense", "expense head", "remarks"],
    "taxable_value": ["taxable value", "taxable amount", "assessable value", "basic amount", "txval"],
    "igst": ["igst", "integrated tax", "iamt"],
    "cgst": ["cgst", "central tax", "camt"],
    "sgst": ["sgst", "utgst", "state tax", "samt"],
    "gst_amount": ["total tax", "gst amount", "total gst", "tax amount", "gst"],
    "total_value": ["invoice value", "total value", "gross total", "bill amount", "net amount", "val"],
    "is_msme": ["msme", "is msme", "udyam", "micro small"],
    "payment_date": ["payment date", "paid date", "settlement date"],
    "tds_deducted": ["tds deducted", "tds amount", "tds"]
}


def parse_purchase_register_file(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """Parses a real CA Purchase Register (.xlsx or .csv) exported from Tally/Zoho/Excel."""
    rows = _read_tabular_rows(file_bytes, filename)
    if not rows:
        raise ValueError("Uploaded Purchase Register file is empty.")

    header_idx, col_map = _find_header_and_map(rows, PURCHASE_ALIAS_GROUPS)
    if "invoice_number" not in col_map and "supplier_gstin" not in col_map:
        raise ValueError(
            "Could not detect Purchase Register columns. Ensure columns include 'Invoice No', 'Supplier GSTIN', and 'Taxable Value' / 'GST'."
        )

    records: List[Dict[str, Any]] = []
    for row in rows[header_idx + 1:]:
        if not row or all(c is None or str(c).strip() == "" for c in row):
            continue

        def get_val(key: str, default: Any = "") -> Any:
            idx = col_map.get(key)
            if idx is None or idx >= len(row):
                return default
            return row[idx]

        inv_no = _clean_str(get_val("invoice_number"))
        gstin = _clean_str(get_val("supplier_gstin")).upper()
        name = _clean_str(get_val("supplier_name")) or "Unknown Vendor"

        # Skip Tally 'Grand Total' summary rows
        if name.lower().startswith("grand total") or inv_no.lower().startswith("total"):
            continue
        if not inv_no and not gstin:
            continue

        taxable = _parse_float(get_val("taxable_value"))
        igst = _parse_float(get_val("igst"))
        cgst = _parse_float(get_val("cgst"))
        sgst = _parse_float(get_val("sgst"))
        explicit_gst = _parse_float(get_val("gst_amount"))
        gst_amt = explicit_gst if explicit_gst > 0 else round(igst + cgst + sgst, 2)
        total_val = _parse_float(get_val("total_value")) or round(taxable + gst_amt, 2)

        records.append({
            "invoice_number": inv_no or f"ROW-{len(records)+1}",
            "supplier_gstin": gstin,
            "supplier_name": name,
            "description": _clean_str(get_val("description")),
            "invoice_date": _parse_date(get_val("invoice_date")) or "2024-09-01",
            "taxable_value": round(taxable, 2),
            "igst": round(igst, 2),
            "cgst": round(cgst, 2),
            "sgst": round(sgst, 2),
            "gst_amount": round(gst_amt, 2),
            "total_value": round(total_val, 2),
            "is_msme": _parse_bool(get_val("is_msme")),
            "payment_date": _parse_date(get_val("payment_date")),
            "tds_deducted": round(_parse_float(get_val("tds_deducted")), 2),
        })

    return {
        "filename": filename,
        "detected_header_row": header_idx + 1,
        "mapped_columns": list(col_map.keys()),
        "record_count": len(records),
        "records": records
    }


def parse_gstr2b_file(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Parses either:
    1. Official GST Portal GSTR-2B JSON (`data.docdata.b2b[].inv[]`), OR
    2. Excel/CSV GSTR-2B export (.xlsx / .csv).
    """
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    if ext == "json":
        raw = json.loads(file_bytes.decode("utf-8-sig"))
        data_root = raw.get("data", raw)
        docdata = data_root.get("docdata", data_root)
        b2b_list = docdata.get("b2b", [])

        records: List[Dict[str, Any]] = []
        for supplier_block in b2b_list:
            ctin = _clean_str(supplier_block.get("ctin")).upper()
            trdnm = _clean_str(supplier_block.get("trdnm")) or ctin
            for inv in supplier_block.get("inv", []):
                inum = _clean_str(inv.get("inum"))
                idt = _parse_date(inv.get("dt")) or "2024-09-01"
                val = _parse_float(inv.get("val"))
                # Items can be at inv['items'] or summary directly on inv
                items = inv.get("items", [])
                if items:
                    txval = sum(_parse_float(it.get("txval")) for it in items)
                    igst = sum(_parse_float(it.get("igst")) for it in items)
                    cgst = sum(_parse_float(it.get("cgst")) for it in items)
                    sgst = sum(_parse_float(it.get("sgst")) for it in items)
                else:
                    txval = _parse_float(inv.get("txval"))
                    igst = _parse_float(inv.get("igst"))
                    cgst = _parse_float(inv.get("cgst"))
                    sgst = _parse_float(inv.get("sgst"))

                gst_amt = round(igst + cgst + sgst, 2)
                records.append({
                    "invoice_number": inum,
                    "supplier_gstin": ctin,
                    "supplier_name": trdnm,
                    "invoice_date": idt,
                    "taxable_value": round(txval, 2),
                    "igst": round(igst, 2),
                    "cgst": round(cgst, 2),
                    "sgst": round(sgst, 2),
                    "gst_amount": gst_amt,
                    "total_value": round(val or (txval + gst_amt), 2),
                    "itc_availability": _clean_str(inv.get("itcavl", "Y")),
                })

        return {
            "filename": filename,
            "format": "OFFICIAL_GSTN_2B_JSON",
            "record_count": len(records),
            "records": records
        }
    else:
        parsed = parse_purchase_register_file(file_bytes, filename)
        parsed["format"] = f"TABULAR_{ext.upper()}"
        return parsed
