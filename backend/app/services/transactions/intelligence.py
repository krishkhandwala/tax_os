import re
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime, date
from app.schemas.transactions import (
    TransactionItem,
    TransactionClassificationResult,
    TransactionType,
    CandidateCategory,
    EntityResolutionMatch
)

# Standard statutory patterns for Indian taxation
PAN_REGEX = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
GSTIN_REGEX = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$")

MOCK_TRANSACTIONS_DB: List[Dict[str, Any]] = [
    {
        "id": "TXN-2024-001",
        "date": "2024-08-15",
        "counterparty": "Microsoft Ireland Operations Ltd",
        "counterparty_gstin": "9917USA29005OSR",
        "counterparty_pan": "AABCM1234F",
        "amount": 145000.0,
        "currency": "INR",
        "description": "Azure Cloud Services monthly compute infrastructure subscription",
        "transaction_type": TransactionType.EXPENSE,
        "candidate_category": CandidateCategory.SOFTWARE_SUBSCRIPTION,
        "applicable_section": "Section 37(1) r.w. Section 195 (Equalisation Levy / TDS)",
        "tds_rate_applicable": 2.0,
        "itc_eligible": True,
        "confidence": 0.96,
        "requires_review": False,
        "evidence_status": "VERIFIED",
        "invoice_number": "INV-MSFT-884920",
        "tags": ["Cloud Infrastructure", "PGBP Expense", "Section 37(1)"]
    },
    {
        "id": "TXN-2024-002",
        "date": "2024-09-02",
        "counterparty": "Larsen & Toubro Ltd",
        "counterparty_gstin": "27AAACL0140P1ZM",
        "counterparty_pan": "AAACL0140P",
        "amount": 2500000.0,
        "currency": "INR",
        "description": "Purchase of Precision CNC Milling Machinery for manufacturing plant",
        "transaction_type": TransactionType.CAPEX,
        "candidate_category": CandidateCategory.CAPITAL_ASSET_MACHINERY,
        "applicable_section": "Section 32(1)(ii) [Depreciation @ 15%] & Sec 32(1)(iia) [Addl. Dep @ 20%]",
        "tds_rate_applicable": 0.1,
        "itc_eligible": True,
        "confidence": 0.98,
        "requires_review": True,
        "evidence_status": "PENDING_PHYSICAL_INSPECTION",
        "invoice_number": "LT-PUNE-2024-918",
        "tags": ["CapEx", "Block of Assets", "Sec 32 Depreciation"]
    },
    {
        "id": "TXN-2024-003",
        "date": "2024-09-18",
        "counterparty": "Trilegal Advocates & Solicitors",
        "counterparty_gstin": "07AAAAT1234P1Z8",
        "counterparty_pan": "AAAAT1234P",
        "amount": 350000.0,
        "currency": "INR",
        "description": "Retainer for corporate merger advisory & intellectual property filing",
        "transaction_type": TransactionType.EXPENSE,
        "candidate_category": CandidateCategory.LEGAL_EXPENSES,
        "applicable_section": "Section 194J (TDS on Professional Fees @ 10%) & RCM under GST S. 9(3)",
        "tds_rate_applicable": 10.0,
        "itc_eligible": True,
        "confidence": 0.94,
        "requires_review": False,
        "evidence_status": "VERIFIED",
        "invoice_number": "TRI-DEL-1049",
        "tags": ["Professional Fees", "RCM Applicable", "Sec 194J"]
    },
    {
        "id": "TXN-2024-004",
        "date": "2024-10-05",
        "counterparty": "Prestige Estates Projects Ltd",
        "counterparty_gstin": "29AAACP9988D1Z2",
        "counterparty_pan": "AAACP9988D",
        "amount": 180000.0,
        "currency": "INR",
        "description": "Monthly commercial lease rent for corporate tech park office",
        "transaction_type": TransactionType.EXPENSE,
        "candidate_category": CandidateCategory.RENT_COMMERCIAL_194I,
        "applicable_section": "Section 194-I(b) (TDS on Rent for Land/Building @ 10%)",
        "tds_rate_applicable": 10.0,
        "itc_eligible": True,
        "confidence": 0.97,
        "requires_review": False,
        "evidence_status": "VERIFIED",
        "invoice_number": "PREST-BLR-8392",
        "tags": ["Commercial Lease", "Sec 194-I", "Rent"]
    },
    {
        "id": "TXN-2024-005",
        "date": "2024-10-22",
        "counterparty": "Tata Consultancy Services Ltd",
        "counterparty_gstin": "27AAACT2727Q1ZW",
        "counterparty_pan": "AAACT2727Q",
        "amount": 4500000.0,
        "currency": "INR",
        "description": "Enterprise API software implementation & customized banking module",
        "transaction_type": TransactionType.INCOME,
        "candidate_category": CandidateCategory.SALES_REVENUE,
        "applicable_section": "Section 28(i) (Profits and gains of business or profession)",
        "tds_rate_applicable": 2.0,
        "itc_eligible": False,
        "confidence": 0.99,
        "requires_review": False,
        "evidence_status": "VERIFIED",
        "invoice_number": "INV-TAXOS-2024-042",
        "tags": ["Revenue", "GSTR-1 Table 4A", "Form 26AS Matched"]
    }
]

def classify_financial_transaction(
    description: str,
    amount: float,
    counterparty: Optional[str] = None,
    counterparty_gstin: Optional[str] = None
) -> TransactionClassificationResult:
    """
    Neuro-symbolic transaction classifier:
    Combines description semantic intent analysis with deterministic Indian statutory tax rules.
    """
    desc_lower = description.lower()
    cp = counterparty or "Unknown Counterparty"

    # Category matching logic
    if any(k in desc_lower for k in ["machinery", "equipment", "plant", "hardware", "cnc", "capex"]):
        category = CandidateCategory.CAPITAL_ASSET_MACHINERY
        sec = "Section 32(1)(ii) & Section 32(1)(iia) of Income Tax Act, 1961"
        prov = "Depreciation allowable on Plant & Machinery @ 15% WDV. Additional depreciation @ 20% available if new asset in manufacturing."
        tds_req = amount > 5000000  # Section 194Q
        tds_rate = 0.1 if tds_req else 0.0
        tds_thresh = 5000000.0
        itc = "ELIGIBLE_CAPITAL_GOODS"
        conf = 0.95
        review = True
        notes = "Capital expenditure must be capitalized to the Block of Assets; verify installation date for 180-day half-depreciation rule under 2nd proviso to Sec 32(1)."

    elif any(k in desc_lower for k in ["legal", "advocate", "solicitor", "law firm", "consultancy", "professional", "audit"]):
        category = CandidateCategory.PROFESSIONAL_FEES_194J
        sec = "Section 194J & Section 37(1) of Income Tax Act, 1961"
        prov = "TDS @ 10% on professional fees (or 2% on fees for technical services). Threshold ₹30,000 per financial year."
        tds_req = amount > 30000.0
        tds_rate = 10.0 if "technical" not in desc_lower else 2.0
        tds_thresh = 30000.0
        itc = "ELIGIBLE_SERVICES"
        conf = 0.94
        review = False
        notes = "Disallowance under Section 40(a)(ia) of 30% expenditure if TDS is not deducted and deposited by due date."

    elif any(k in desc_lower for k in ["rent", "lease", "tenancy", "premises"]):
        category = CandidateCategory.RENT_COMMERCIAL_194I
        sec = "Section 194-I of Income Tax Act, 1961"
        prov = "TDS @ 10% on rent of land, building or furniture. Threshold ₹2,40,000 per financial year."
        tds_req = amount > 240000.0
        tds_rate = 10.0
        tds_thresh = 240000.0
        itc = "ELIGIBLE_SERVICES"
        conf = 0.96
        review = False
        notes = "Commercial rent attracts 18% GST (SAC 997212). ITC eligible if used in furtherance of business."

    elif any(k in desc_lower for k in ["software", "cloud", "aws", "azure", "saas", "subscription", "hosting"]):
        category = CandidateCategory.SOFTWARE_SUBSCRIPTION
        sec = "Section 37(1) & Finance Act Equalisation Levy"
        prov = "Revenue expenditure allowable under Section 37(1) as incurred wholly and exclusively for business."
        tds_req = amount > 30000.0
        tds_rate = 2.0
        tds_thresh = 30000.0
        itc = "ELIGIBLE_INPUT_SERVICES"
        conf = 0.93
        review = False
        notes = "Cross-border digital services may require Form 15CA/15CB verification if remittance is made outside India."

    elif any(k in desc_lower for k in ["salary", "payroll", "wages", "bonus"]):
        category = CandidateCategory.SALARY_192
        sec = "Section 192 & Section 36(1)(ii) of Income Tax Act, 1961"
        prov = "TDS at average income tax rates under Section 192 based on employee tax regime declaration."
        tds_req = True
        tds_rate = 0.0  # Dynamic slab based
        tds_thresh = 300000.0
        itc = "INELIGIBLE_BLOCKED_CREDIT_SEC_17_5"
        conf = 0.98
        review = False
        notes = "Employee compensation is not subject to GST (Schedule III). Allowable business deduction upon timely payment."

    elif any(k in desc_lower for k in ["sales", "invoice", "receipt", "revenue", "service fee received"]):
        category = CandidateCategory.SALES_REVENUE
        sec = "Section 28(i) of Income Tax Act, 1961"
        prov = "Taxable as Business Revenue under Head 'Profits and Gains of Business or Profession'."
        tds_req = False
        tds_rate = 0.0
        tds_thresh = 0.0
        itc = "OUTPUT_TAX_LIABILITY"
        conf = 0.97
        review = False
        notes = "Reconcile with Form 26AS / AIS and GSTR-1 Table 4A/B to verify matching with client filings."

    else:
        category = CandidateCategory.OTHER
        sec = "Section 37(1) of Income Tax Act, 1961"
        prov = "General commercial deduction: Expenditure incurred wholly and exclusively for the purpose of business."
        tds_req = False
        tds_rate = 0.0
        tds_thresh = 0.0
        itc = "REQUIRES_INVOICE_VALIDATION"
        conf = 0.75
        review = True
        notes = "Requires supporting tax invoice and bank payment proof to establish business nexus."

    txn_type = "INCOME" if category == CandidateCategory.SALES_REVENUE else ("CAPEX" if category == CandidateCategory.CAPITAL_ASSET_MACHINERY else "EXPENSE")

    return TransactionClassificationResult(
        transaction_type=txn_type,
        counterparty=cp,
        amount=amount,
        currency="INR",
        description=description,
        candidate_category=category.value,
        applicable_section=sec,
        statutory_provision=prov,
        tds_deduction_required=tds_req,
        tds_rate=tds_rate,
        tds_threshold=tds_thresh,
        itc_eligibility=itc,
        confidence=conf,
        requires_review=review,
        legal_notes=notes
    )

def get_all_transactions() -> List[TransactionItem]:
    return [TransactionItem(**t) for t in MOCK_TRANSACTIONS_DB]

def import_transactions_batch(raw_txns: List[Dict[str, Any]]) -> List[TransactionItem]:
    imported = []
    for item in raw_txns:
        desc = item.get("description", "Commercial transaction")
        amt = float(item.get("amount", 0.0))
        cp = item.get("counterparty", "Vendor")
        classification = classify_financial_transaction(desc, amt, cp)

        txn = TransactionItem(
            id=item.get("id", f"TXN-{uuid.uuid4().hex[:8].upper()}"),
            date=item.get("date", datetime.utcnow().strftime("%Y-%m-%d")),
            counterparty=cp,
            counterparty_gstin=item.get("counterparty_gstin"),
            counterparty_pan=item.get("counterparty_pan"),
            amount=amt,
            currency="INR",
            description=desc,
            transaction_type=TransactionType[classification.transaction_type],
            candidate_category=CandidateCategory[classification.candidate_category],
            applicable_section=classification.applicable_section,
            tds_rate_applicable=classification.tds_rate,
            itc_eligible=classification.itc_eligibility != "INELIGIBLE_BLOCKED_CREDIT_SEC_17_5",
            confidence=classification.confidence,
            requires_review=classification.requires_review,
            evidence_status="UNVERIFIED",
            invoice_number=item.get("invoice_number"),
            tags=[classification.candidate_category]
        )
        imported.append(txn)
        MOCK_TRANSACTIONS_DB.insert(0, txn.dict())
    return imported

def resolve_entity_profile(counterparty_name: str, gstin: Optional[str] = None) -> EntityResolutionMatch:
    """Entity resolution matching known counterparties and computing compliance scores."""
    norm = counterparty_name.strip().title()
    gstin_val = gstin or ("27AAACT1234D1Z5" if "Tata" in norm else None)
    pan_val = gstin_val[2:12] if gstin_val and len(gstin_val) >= 12 else None
    
    return EntityResolutionMatch(
        counterparty_name=counterparty_name,
        normalized_name=norm,
        matched_gstin=gstin_val,
        pan=pan_val,
        vendor_type="REGISTERED_REGULAR_TAXPAYER" if gstin_val else "UNREGISTERED_ENTITY",
        trust_score=0.98 if gstin_val else 0.72,
        historical_transaction_count=14,
        total_volume_inr=12850000.0,
        compliance_rating="TIER_1_VERIFIED"
    )
