"""
TaxOS Dataset Generator
Generates verified, source-grounded synthetic training records across all 10 statutory categories.
"""

import json
import os
from typing import List, Dict, Any
from backend.dataset.schema import TrainingCategory, TrainingRecord


DEFAULT_SYSTEM_PROMPT = (
    "You are TaxOS, an expert Indian Taxation Intelligence Model. You provide legally grounded, "
    "mathematically deterministic, and version-aware advice referencing the Income Tax Act, 1961, "
    "CGST Act, 2017, Finance (No. 2) Act, 2024, and relevant CBDT/CBIC rules."
)


RAW_DATASET_TEMPLATES: List[Dict[str, Any]] = [
    # 1. Statutory Interpretation
    {
        "record_id": "TAXOS-TRN-0001",
        "category": TrainingCategory.STATUTORY_INTERPRETATION,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "Explain the statutory scope of Section 43B(h) introduced by the Finance Act, 2023 regarding payments to micro and small enterprises.",
        "assistant_answer": (
            "Under Section 43B(h) of the Income-tax Act, 1961, any sum payable by an assessee to a micro or small enterprise "
            "beyond the time limit specified in Section 15 of the Micro, Small and Medium Enterprises Development (MSMED) Act, 2006 "
            "shall be allowed as a deduction only in the previous year in which such sum is actually paid. "
            "Section 15 of the MSMED Act mandates payment within the agreed date (capped at 45 days) or within 15 days if no agreement exists. "
            "Crucially, the proviso allowing deduction on payment before the ITR due date under Section 139(1) does NOT apply to clause (h)."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - PGBP",
        "applicable_law_version": "Finance Act, 2023 onwards (AY 2024-25+)",
        "financial_year": "2024-25",
        "source_ids": ["ACT-ITA1961-SEC43B", "ACT-MSMED2006-SEC15"],
        "section_references": ["Section 43B(h)", "Section 15 MSMED Act"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 2. Tax QA
    {
        "record_id": "TAXOS-TRN-0002",
        "category": TrainingCategory.TAX_QA,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "What is the standard deduction amount for salaried employees under the new tax regime (Section 115BAC) for Assessment Year 2025-26?",
        "assistant_answer": (
            "Pursuant to the amendments enacted by the Finance (No. 2) Act, 2024, the standard deduction under Section 16(ia) "
            "available to individual salaried taxpayers opting for the new tax regime under Section 115BAC(1A) has been increased "
            "from ₹50,000 to ₹75,000 effective Assessment Year 2025-26 (Financial Year 2024-25)."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - Salary",
        "applicable_law_version": "Finance (No. 2) Act, 2024",
        "financial_year": "2024-25",
        "source_ids": ["ACT-FA2024-SEC16", "ACT-ITA1961-SEC115BAC"],
        "section_references": ["Section 16(ia)", "Section 115BAC(1A)"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 3. Numerical Calculations
    {
        "record_id": "TAXOS-TRN-0003",
        "category": TrainingCategory.NUMERICAL_CALCULATIONS,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "Calculate the tax payable on Long Term Capital Gains under Section 112A of ₹3,50,000 from listed equity shares sold on 1st September 2024.",
        "assistant_answer": (
            "For transfers of listed equity shares on or after 23rd July 2024 (Finance (No. 2) Act, 2024):\n"
            "1. Statutory Exemption under Section 112A is ₹1,25,000 (increased from ₹1,00,000).\n"
            "2. Taxable LTCG = ₹3,50,000 - ₹1,25,000 = ₹2,25,000.\n"
            "3. Applicable Special Tax Rate = 12.5% (increased from 10%).\n"
            "4. Base Tax = ₹2,25,000 × 12.5% = ₹28,125.\n"
            "5. Health and Education Cess @ 4% = ₹1,125.\n"
            "6. Total Tax Liability = ₹29,250."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - Capital Gains",
        "applicable_law_version": "Finance (No. 2) Act, 2024",
        "financial_year": "2024-25",
        "source_ids": ["ACT-FA2024-SEC112A"],
        "section_references": ["Section 112A", "Section 112"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 4. Scenario-Based Legal Reasoning
    {
        "record_id": "TAXOS-TRN-0004",
        "category": TrainingCategory.SCENARIO_REASONING,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "A manufacturing firm acquires a new CNC machine worth ₹25 Lakh on 15th October 2024 and puts it to use on 20th November 2024. How much depreciation and additional depreciation can be claimed in FY 2024-25?",
        "assistant_answer": (
            "Under Section 32 of the Income-tax Act, 1961:\n"
            "1. The machinery was put to use for fewer than 180 days in the previous year (20th Nov to 31st Mar = 132 days).\n"
            "2. Under the 2nd proviso to Section 32(1), normal depreciation is restricted to 50% of the prescribed 15% rate = 7.5%.\n"
            "   Normal Depreciation = ₹25,00,000 × 7.5% = ₹1,87,500.\n"
            "3. Additional Depreciation under Section 32(1)(iia) is restricted to 50% of 20% = 10%.\n"
            "   Additional Depreciation = ₹25,00,000 × 10% = ₹2,50,000.\n"
            "4. Total Depreciation claimable for FY 2024-25 = ₹4,37,500.\n"
            "Note: The balance 50% of additional depreciation (10% = ₹2,50,000) will be allowable in the immediately succeeding year."
        ),
        "jurisdiction": "India",
        "tax_domain": "Corporate Tax - Depreciation",
        "applicable_law_version": "Income-tax Act, 1961",
        "financial_year": "2024-25",
        "source_ids": ["ACT-ITA1961-SEC32"],
        "section_references": ["Section 32(1)(ii)", "Section 32(1)(iia)", "2nd Proviso to Section 32(1)"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 5. Compliance Questions
    {
        "record_id": "TAXOS-TRN-0005",
        "category": TrainingCategory.COMPLIANCE_QUESTIONS,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "What are the statutory installment dates and cumulative percentages for payment of Advance Tax by corporate assessees under Section 211?",
        "assistant_answer": (
            "Under Section 211 of the Income-tax Act, 1961, corporate assessees must pay advance tax in four installments:\n"
            "1. 1st Installment (on or before 15th June): Not less than 15% of advance tax.\n"
            "2. 2nd Installment (on or before 15th September): Not less than 45% of advance tax.\n"
            "3. 3rd Installment (on or before 15th December): Not less than 75% of advance tax.\n"
            "4. 4th Installment (on or before 15th March): 100% of advance tax.\n"
            "Shortfall attracts interest under Section 234C."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - Advance Tax",
        "applicable_law_version": "Income-tax Act, 1961",
        "financial_year": "2024-25",
        "source_ids": ["ACT-ITA1961-SEC211", "ACT-ITA1961-SEC234C"],
        "section_references": ["Section 211", "Section 234C"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 6. Exception Identification
    {
        "record_id": "TAXOS-TRN-0006",
        "category": TrainingCategory.EXCEPTION_IDENTIFICATION,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "Does Section 43B(h) apply to outstanding dues payable to medium enterprises or traders registered under Udyam?",
        "assistant_answer": (
            "Section 43B(h) contains clear statutory exceptions:\n"
            "1. Medium Enterprises: Section 43B(h) explicitly mentions 'micro or small enterprise'. Outstanding dues to Medium Enterprises are NOT covered.\n"
            "2. Wholesale & Retail Traders: As clarified by Office Memorandum No. 5/2(2)/2021-E/P & G/Policy dated 02.07.2021 issued by the Ministry of MSME, "
            "retail and wholesale traders registered on Udyam are eligible only for Priority Sector Lending (PSL) benefits and are excluded from Chapter V (delayed payments) of the MSMED Act, 2006. "
            "Consequently, Section 43B(h) does not disallow payments to trader entities."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - PGBP",
        "applicable_law_version": "Income-tax Act, 1961 read with MSMED Act, 2006",
        "financial_year": "2024-25",
        "source_ids": ["ACT-ITA1961-SEC43B", "MSME-OM-2021"],
        "section_references": ["Section 43B(h)", "Section 2(n) MSMED Act"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 7. Case-Law Interpretation
    {
        "record_id": "TAXOS-TRN-0007",
        "category": TrainingCategory.CASE_LAW_INTERPRETATION,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "What is the binding rule established by the Supreme Court in Checkmate Services P. Ltd. regarding employee contributions to PF and ESI?",
        "assistant_answer": (
            "In Checkmate Services P. Ltd. v. CIT [2022] 448 ITR 518 (SC), the Supreme Court ruled that:\n"
            "1. There is an essential statutory distinction between employer's contribution governed by Section 43B and employees' contribution governed by Section 36(1)(va).\n"
            "2. Section 43B allows deduction if payment is made on or before the due date for filing return under Section 139(1).\n"
            "3. In contrast, employee contributions deducted from salary are held in trust. Under Section 36(1)(va), they MUST be deposited into the respective fund on or before the due date prescribed under the relevant welfare Act (e.g. 15th of the following month for PF/ESI).\n"
            "4. Deposits made after the statutory due date under the PF/ESI Act cannot be claimed, and Section 43B cannot override Section 36(1)(va)."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - Case Law",
        "applicable_law_version": "Income-tax Act, 1961",
        "financial_year": "2024-25",
        "source_ids": ["SC-CHECKMATE-2022", "ACT-ITA1961-SEC36"],
        "section_references": ["Section 36(1)(va)", "Section 2(24)(x)", "Section 43B"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 8. Historical Law Comparison
    {
        "record_id": "TAXOS-TRN-0008",
        "category": TrainingCategory.HISTORICAL_LAW_COMPARISON,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "Compare the Short-Term Capital Gains (STCG) tax rate on listed equity shares under Section 111A before and after the Finance (No. 2) Act, 2024.",
        "assistant_answer": (
            "Under Section 111A of the Income-tax Act, 1961:\n"
            "1. Prior to 23rd July 2024: STCG on transfer of listed equity shares subject to Securities Transaction Tax (STT) was taxable at 15%.\n"
            "2. On or after 23rd July 2024 (Amended by Finance (No. 2) Act, 2024): The rate of STCG under Section 111A increased to 20%.\n"
            "This change applies uniformly to individuals, HUFs, firms, and companies."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - Capital Gains",
        "applicable_law_version": "Finance (No. 2) Act, 2024",
        "financial_year": "2024-25",
        "source_ids": ["ACT-FA2024-SEC111A"],
        "section_references": ["Section 111A"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 9. Cross-Section Dependencies
    {
        "record_id": "TAXOS-TRN-0009",
        "category": TrainingCategory.CROSS_SECTION_DEPENDENCIES,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "How does Section 16(2)(aa) of the CGST Act interact with Section 37 and Section 38 regarding Input Tax Credit entitlement?",
        "assistant_answer": (
            "Under the CGST Act, 2017:\n"
            "1. Section 16(2)(aa) mandates that a recipient can claim Input Tax Credit (ITC) only if the details of the invoice or debit note have been furnished by the supplier in their GSTR-1 under Section 37.\n"
            "2. Furthermore, such details must have been communicated to the recipient in an auto-generated statement under Section 38 (Form GSTR-2B).\n"
            "3. If the supplier fails to upload the invoice or defaults on tax payment, the recipient's ITC is legally blocked notwithstanding physical possession of the invoice."
        ),
        "jurisdiction": "India",
        "tax_domain": "GST - Input Tax Credit",
        "applicable_law_version": "CGST Act, 2017",
        "financial_year": "2024-25",
        "source_ids": ["ACT-CGST2017-SEC16", "ACT-CGST2017-SEC37", "ACT-CGST2017-SEC38"],
        "section_references": ["Section 16(2)(aa)", "Section 37", "Section 38"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    },
    # 10. Tax Planning Scenarios
    {
        "record_id": "TAXOS-TRN-0010",
        "category": TrainingCategory.TAX_PLANNING,
        "system_prompt": DEFAULT_SYSTEM_PROMPT,
        "user_question": "Explain how a salaried individual under the Old Tax Regime can utilize Section 80CCD(1B) beyond the Section 80C threshold.",
        "assistant_answer": (
            "Under the Income-tax Act, 1961:\n"
            "1. Section 80CCE caps the aggregate deductions under Section 80C, 80CCC, and 80CCD(1) at ₹1,50,000.\n"
            "2. Section 80CCD(1B) provides an exclusive additional deduction of up to ₹50,000 for voluntary contributions to the National Pension System (NPS Tier-1 account).\n"
            "3. This ₹50,000 deduction is strictly over and above the ₹1,50,000 ceiling of Section 80C, allowing an aggregate deduction of ₹2,00,000 under the Old Regime.\n"
            "4. Note: This deduction is not available under the New Tax Regime (Section 115BAC), except for employer contributions under Section 80CCD(2)."
        ),
        "jurisdiction": "India",
        "tax_domain": "Income Tax - Chapter VI-A",
        "applicable_law_version": "Income-tax Act, 1961",
        "financial_year": "2024-25",
        "source_ids": ["ACT-ITA1961-SEC80CCD", "ACT-ITA1961-SEC80CCE"],
        "section_references": ["Section 80CCD(1B)", "Section 80C", "Section 80CCE", "Section 115BAC"],
        "verification_status": "VERIFIED",
        "reviewer": "Principal Tax Architect",
        "last_verification_date": "2024-11-15"
    }
]


def generate_and_save_datasets(output_dir: str = "backend/dataset") -> Dict[str, Any]:
    os.makedirs(output_dir, exist_ok=True)
    records = [TrainingRecord(**tmpl) for tmpl in RAW_DATASET_TEMPLATES]

    # Split: 7 train, 2 val, 1 test
    train_records = records[:7]
    val_records = records[7:9]
    test_records = records[9:]

    files = {
        "train": os.path.join(output_dir, "train.jsonl"),
        "val": os.path.join(output_dir, "val.jsonl"),
        "test": os.path.join(output_dir, "test.jsonl")
    }

    for split, path, recs in [("train", files["train"], train_records), ("val", files["val"], val_records), ("test", files["test"], test_records)]:
        with open(path, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r.model_dump(), ensure_ascii=False) + "\n")

    return {
        "output_dir": output_dir,
        "train_count": len(train_records),
        "val_count": len(val_records),
        "test_count": len(test_records),
        "total_count": len(records),
        "files": files
    }


if __name__ == "__main__":
    res = generate_and_save_datasets()
    print("Dataset generation completed successfully:", res)
