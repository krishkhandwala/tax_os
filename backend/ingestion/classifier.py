"""
TaxOS Document Classifier & Metadata Extractor
Classifies legal documents and identifies issuing authorities, tax domains, and dates.
"""

import re
from typing import Tuple, Dict, Any, Optional
from datetime import datetime
from backend.ingestion.schemas import DocumentType, TaxDomain


class StatutoryDocumentClassifier:
    """Classifies statutory text into DocumentType, TaxDomain, Authority, and extracts dates."""

    TYPE_PATTERNS = {
        DocumentType.FINANCE_ACT: [r"\bFinance\s+(?:\(No\.\s*2\)\s+)?Act\b", r"\bTHE FINANCE ACT\b"],
        DocumentType.BARE_ACT: [r"\bINCOME-TAX ACT,\s*1961\b", r"\bCENTRAL GOODS AND SERVICES TAX ACT\b", r"\bTHE INCOME-TAX ACT\b"],
        DocumentType.RULES: [r"\bIncome-tax Rules\b", r"\bGoods and Services Tax Rules\b", r"\bRULES,\s*\d{4}\b"],
        DocumentType.NOTIFICATION: [r"\bNOTIFICATION\s+NO\b", r"\bS\.O\.\s*\d+\(E\)\b", r"\bG\.S\.R\.\s*\d+\(E\)\b"],
        DocumentType.CIRCULAR: [r"\bCIRCULAR\s+NO\b", r"\bCircular\s+No\.\s*\d+/\d+\b"],
        DocumentType.JUDGMENT: [r"\bIN THE SUPREME COURT OF INDIA\b", r"\bIN THE HIGH COURT OF\b", r"\bAPPELLATE TRIBUNAL\b", r"\bCIVIL APPEAL NO\b"],
        DocumentType.ORDER: [r"\bORDER UNDER SECTION\b", r"\bASSESSMENT ORDER\b"],
        DocumentType.GUIDANCE_DOCUMENT: [r"\bGUIDANCE NOTE\b", r"\bINSTRUCTION NO\b", r"\bFREQUENTLY ASKED QUESTIONS\b"]
    }

    AUTHORITY_PATTERNS = [
        ("Supreme Court of India", r"\bSUPREME COURT OF INDIA\b"),
        ("High Court of Delhi", r"\bHIGH COURT OF DELHI\b"),
        ("High Court of Bombay", r"\bHIGH COURT OF BOMBAY\b"),
        ("Central Board of Direct Taxes (CBDT)", r"\bCENTRAL BOARD OF DIRECT TAXES\b|\bCBDT\b"),
        ("Central Board of Indirect Taxes and Customs (CBIC)", r"\bCENTRAL BOARD OF INDIRECT TAXES\b|\bCBIC\b"),
        ("Ministry of Finance, Government of India", r"\bMINISTRY OF FINANCE\b"),
        ("Parliament of India", r"\bPARLIAMENT OF INDIA\b|\bBE it enacted by Parliament\b")
    ]

    DOMAIN_PATTERNS = [
        (TaxDomain.GST, r"\bCGST\b|\bIGST\b|\bSGST\b|\bGoods and Services Tax\b|\bInput Tax Credit\b"),
        (TaxDomain.TDS_TCS, r"\bTax Deducted at Source\b|\bTDS\b|\bTCS\b|\bSection 194\b|\bSection 206\b"),
        (TaxDomain.CORPORATE_TAX, r"\b115BAA\b|\b115BAB\b|\bDomestic Company\b|\bCorporate Tax\b"),
        (TaxDomain.INTERNATIONAL_TAX, r"\bEqualisation Levy\b|\bTransfer Pricing\b|\bDouble Taxation\b|\bDTAA\b"),
        (TaxDomain.CUSTOMS, r"\bCustoms Act\b|\bBasic Customs Duty\b|\bImport Tariff\b"),
        (TaxDomain.INCOME_TAX, r"\bIncome-tax\b|\bAssessment Year\b|\bPrevious Year\b|\bSection 115BAC\b|\bSection 112A\b")
    ]

    def classify(self, text: str, filename: str = "") -> Tuple[DocumentType, TaxDomain, str]:
        combined = f"{filename} {text[:2500]}"

        # Document Type
        doc_type = DocumentType.BARE_ACT
        for dt, patterns in self.TYPE_PATTERNS.items():
            if any(re.search(p, combined, re.IGNORECASE) for p in patterns):
                doc_type = dt
                break

        # Authority
        authority = "Government of India"
        for auth_name, pat in self.AUTHORITY_PATTERNS:
            if re.search(pat, combined, re.IGNORECASE):
                authority = auth_name
                break

        # Tax Domain
        domain = TaxDomain.INCOME_TAX
        for dom, pat in self.DOMAIN_PATTERNS:
            if re.search(pat, combined, re.IGNORECASE):
                domain = dom
                break

        return doc_type, domain, authority

    def extract_dates(self, text: str) -> Dict[str, Optional[str]]:
        """Extract publication and effective dates from document preamble."""
        header = text[:3000]
        dates = {"publication_date": None, "effective_date": None}

        # Date pattern like: 16th August, 2024 or 16-08-2024 or 2024-08-16
        pub_match = re.search(r"(?:dated|notified on|gazette on|new delhi, the)\s*(\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+,?\s+\d{4})", header, re.IGNORECASE)
        eff_match = re.search(r"(?:shall come into force on|with effect from|w\.e\.f\.|effective from)\s*(?:the\s*)?(\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+,?\s+\d{4}|1st day of [A-Za-z]+, \d{4})", header, re.IGNORECASE)

        if pub_match:
            dates["publication_date"] = pub_match.group(1).strip()
        if eff_match:
            dates["effective_date"] = eff_match.group(1).strip()

        return dates
