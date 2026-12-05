"""
TaxOS India Compliance Validators
Adopts battle-tested validation patterns from open-source Indian GST/tax toolkits
(gstextract-core, India Compliance / ERPNext):
1. Official Luhn Mod-36 GSTIN Checksum & State Code Decoder
2. PAN Structure & Entity-Type Decoder (4th char)
3. Place-of-Supply Validator (Intra-State CGST+SGST vs Inter-State IGST)
4. Section 17(5) CGST Blocked Input Tax Credit Screener
"""

import re
from typing import Any, Dict, List, Optional

GST_STATE_CODES: Dict[str, str] = {
    "01": "Jammu & Kashmir", "02": "Himachal Pradesh", "03": "Punjab", "04": "Chandigarh",
    "05": "Uttarakhand", "06": "Haryana", "07": "Delhi", "08": "Rajasthan",
    "09": "Uttar Pradesh", "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh",
    "13": "Nagaland", "14": "Manipur", "15": "Mizoram", "16": "Tripura",
    "17": "Meghalaya", "18": "Assam", "19": "West Bengal", "20": "Jharkhand",
    "21": "Odisha", "22": "Chhattisgarh", "23": "Madhya Pradesh", "24": "Gujarat",
    "26": "Dadra & Nagar Haveli and Daman & Diu", "27": "Maharashtra", "29": "Karnataka",
    "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu",
    "34": "Puducherry", "35": "Andaman & Nicobar", "36": "Telangana",
    "37": "Andhra Pradesh", "38": "Ladakh", "97": "Other Territory"
}

PAN_ENTITY_TYPES: Dict[str, str] = {
    "P": "Individual",
    "C": "Company",
    "F": "Partnership Firm / LLP",
    "H": "Hindu Undivided Family (HUF)",
    "T": "Trust",
    "A": "Association of Persons (AOP)",
    "B": "Body of Individuals (BOI)",
    "L": "Local Authority",
    "G": "Government"
}

_MOD36_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_GSTIN_REGEX = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$")


def compute_gstin_checksum(gstin_14: str) -> str:
    """Computes the official 15th check digit of an Indian GSTIN using Luhn Mod-36."""
    factor = 1
    total = 0
    for ch in gstin_14.upper():
        code_point = _MOD36_CHARS.index(ch)
        addend = factor * code_point
        factor = 2 if factor == 1 else 1
        addend = (addend // 36) + (addend % 36)
        total += addend
    remainder = total % 36
    check_code = (36 - remainder) % 36
    return _MOD36_CHARS[check_code]


def validate_gstin(gstin: str) -> Dict[str, Any]:
    """Validates GSTIN syntax, state code, embedded PAN, and Luhn Mod-36 check digit."""
    g = (gstin or "").strip().upper()
    if len(g) != 15:
        return {"valid": False, "gstin": g, "error": f"GSTIN must be 15 characters (got {len(g)})."}

    if not _GSTIN_REGEX.match(g):
        return {"valid": False, "gstin": g, "error": "Invalid GSTIN format (expected 2-digit state + 10-char PAN + entity + Z + checksum)."}

    state_code = g[:2]
    if state_code not in GST_STATE_CODES:
        return {"valid": False, "gstin": g, "error": f"Invalid Indian GST State Code '{state_code}'."}

    expected_check = compute_gstin_checksum(g[:14])
    checksum_ok = (g[14] == expected_check)
    pan = g[2:12]
    entity_type = PAN_ENTITY_TYPES.get(pan[3], "Other Entity")

    return {
        "valid": checksum_ok,
        "gstin": g,
        "state_code": state_code,
        "state_name": GST_STATE_CODES[state_code],
        "embedded_pan": pan,
        "entity_type": entity_type,
        "checksum_valid": checksum_ok,
        "expected_checksum": expected_check,
        "error": None if checksum_ok else f"GSTIN checksum mismatch (expected 15th char '{expected_check}', got '{g[14]}')."
    }


def validate_place_of_supply(
    client_gstin: str,
    supplier_gstin: str,
    igst: float,
    cgst: float,
    sgst: float
) -> Optional[Dict[str, Any]]:
    """
    Validates Intra-State (CGST+SGST) vs Inter-State (IGST) tax head rules under IGST/CGST Act.
    Catches wrong tax head billing errors before GSTR-3B filing.
    """
    c_state = (client_gstin or "").strip()[:2]
    s_state = (supplier_gstin or "").strip()[:2]
    if c_state not in GST_STATE_CODES or s_state not in GST_STATE_CODES:
        return None

    is_same_state = (c_state == s_state)
    if is_same_state and igst > 0 and (cgst == 0 and sgst == 0):
        return {
            "issue_type": "WRONG_TAX_HEAD_INTRA_STATE",
            "severity": "HIGH",
            "note": f"Both buyer and supplier are in {GST_STATE_CODES[c_state]} ({c_state}), but IGST (Rs {igst:,.0f}) was charged instead of CGST+SGST."
        }
    if not is_same_state and (cgst > 0 or sgst > 0) and igst == 0:
        return {
            "issue_type": "WRONG_TAX_HEAD_INTER_STATE",
            "severity": "HIGH",
            "note": f"Inter-state supply ({GST_STATE_CODES[s_state]} -> {GST_STATE_CODES[c_state]}), but CGST+SGST (Rs {cgst+sgst:,.0f}) was charged instead of IGST."
        }
    if cgst > 0 and sgst > 0 and abs(cgst - sgst) > 1.0:
        return {
            "issue_type": "CGST_SGST_UNEQUAL",
            "severity": "MEDIUM",
            "note": f"CGST (Rs {cgst:,.2f}) and SGST (Rs {sgst:,.2f}) are unequal on intra-state invoice."
        }
    return None


def check_blocked_itc_17_5(description: str, supplier_name: str = "") -> Optional[Dict[str, Any]]:
    """Screens invoice descriptions for Section 17(5) CGST blocked Input Tax Credits."""
    text = f"{supplier_name} {description}".lower()
    blocked_patterns = [
        (["catering", "food", "beverage", "restaurant", "zomato", "swiggy", "lunch", "dinner", "hotel stay"],
         "Section 17(5)(b)(i): Food, beverages, and outdoor catering ITC is blocked."),
        (["club membership", "gym", "fitness", "health club", "beauty treatment"],
         "Section 17(5)(b)(ii): Membership of club, health, and fitness centre ITC is blocked."),
        (["passenger car", "motor car", "suv", "sedan", "car insurance"],
         "Section 17(5)(a): Passenger motor vehicle (<= 13 seats) ITC is blocked."),
        (["free sample", "diwali gift", "corporate gift", "personal gift"],
         "Section 17(5)(h): Goods disposed of by way of gift or free samples — ITC is blocked.")
    ]
    for keywords, statutory_note in blocked_patterns:
        if any(k in text for k in keywords):
            return {
                "issue_type": "BLOCKED_ITC_SEC_17_5",
                "severity": "HIGH",
                "note": statutory_note
            }
    return None
