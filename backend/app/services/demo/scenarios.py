from typing import List, Dict, Any
from app.schemas.demo import DemoScenarioSummary, DemoScenarioDetail

DEMO_SCENARIOS_DATA: Dict[str, DemoScenarioDetail] = {
    "TECH_STARTUP": DemoScenarioDetail(
        scenario=DemoScenarioSummary(
            id="TECH_STARTUP",
            title="SaaS & Tech Startup Workspace",
            category="BUSINESS_CORPORATE",
            target_persona="Founders, CFOs, Startup CAs",
            description="High-growth SaaS startup with international cloud hosting, software exports, and developer payroll.",
            assessee_name="NexaCloud Technologies Pvt Ltd",
            pan="AABCN1234F",
            gstin="27AABCN1234F1Z2",
            annual_volume="₹1.80 Cr Turnover",
            key_highlights=[
                "Turnover: ₹1,80,00,000 across US SaaS exports & domestic clients",
                "Cloud infrastructure expenses: ₹18,00,000 (S. 37(1) & TDS @ 2%)",
                "BKC Mumbai Commercial Lease: ₹24,00,000 (10% TDS u/s 194-I)",
                "Verified Form 26AS TDS credits: ₹12,50,000 available for offset",
                "New Regime Section 115BAC saves ₹3,24,000 over Old Regime"
            ]
        ),
        tax_computation_input={
            "financial_year": "2024-25",
            "assessment_year": "2025-26",
            "regime": "NEW",
            "salary_income": 0.0,
            "business_profession_income": 5470000.0,
            "house_property_income": 0.0,
            "other_sources_income": 180000.0,
            "tds_paid": 1250000.0,
            "advance_tax_paid": 400000.0
        },
        sample_transactions=[
            {
                "id": "TXN-SAAS-01",
                "date": "2024-10-10",
                "counterparty": "Amazon Web Services India",
                "amount": 1800000.0,
                "description": "Annual enterprise cloud hosting cluster & RDS instances",
                "category": "SOFTWARE_SUBSCRIPTION",
                "section": "Section 37(1) r.w. Section 194J (2% TDS)",
                "tds_rate": 2.0,
                "itc_eligible": True
            },
            {
                "id": "TXN-SAAS-02",
                "date": "2024-10-15",
                "counterparty": "WeWork India Management Pvt Ltd",
                "amount": 2400000.0,
                "description": "Annual commercial office desk lease in BKC Mumbai",
                "category": "RENT_COMMERCIAL_194I",
                "section": "Section 194-I (10% TDS on commercial lease)",
                "tds_rate": 10.0,
                "itc_eligible": True
            },
            {
                "id": "TXN-SAAS-03",
                "date": "2024-10-25",
                "counterparty": "Stripe India Payments",
                "amount": 14500000.0,
                "description": "Payment gateway SaaS export subscription revenue receipts",
                "category": "SALES_REVENUE",
                "section": "Section 28(i) (PGBP Operating Revenue)",
                "tds_rate": 0.0,
                "itc_eligible": False
            }
        ],
        gst_reconciliation_sample=[
            {
                "invoice_number": "AWS-IN-2024-912",
                "supplier_name": "Amazon Web Services India",
                "gstin": "27AABCA1234D1Z1",
                "invoice_value": 2124000.0,
                "tax_amount": 324000.0,
                "status": "MATCHED_IN_2B",
                "itc_status": "ELIGIBLE"
            },
            {
                "invoice_number": "WW-MUM-883",
                "supplier_name": "WeWork India Management Pvt Ltd",
                "gstin": "27AAACW8821L1Z4",
                "invoice_value": 2832000.0,
                "tax_amount": 432000.0,
                "status": "MATCHED_IN_2B",
                "itc_status": "ELIGIBLE"
            }
        ],
        ai_test_queries=[
            "Can a SaaS startup export software services without paying GST under Letter of Undertaking (LUT)?",
            "What is the TDS rate on cloud server hosting payments under Section 194J vs Equalisation Levy?",
            "How does Section 115BAC benefit a private limited company opting for concessional 22% tax under 115BAA?"
        ],
        what_if_simulation_input={
            "title": "Hiring 5 Senior AI Engineers vs Outsourcing to Vendor",
            "scenario_type": "CAPITAL_ASSET_PURCHASE",
            "base_income": 5470000.0,
            "parameters": {"asset_cost": 2500000.0, "is_manufacturing": False, "days_used_in_fy": 210}
        }
    ),

    "MANUFACTURING_CAPEX": DemoScenarioDetail(
        scenario=DemoScenarioSummary(
            id="MANUFACTURING_CAPEX",
            title="Manufacturing Firm & Machinery CapEx",
            category="MANUFACTURING_SME",
            target_persona="Plant Managers, Tax Auditors, Factory Owners",
            description="Precision engineering company deploying ₹35 Lakh CNC machinery with dual depreciation shields.",
            assessee_name="Apex Precision Engineering LLP",
            pan="AAACA9988D",
            gstin="24AAACA9988D1Z9",
            annual_volume="₹4.50 Cr Turnover",
            key_highlights=[
                "Turnover: ₹4,50,00,000 from precision industrial components",
                "CapEx Investment: ₹35,00,000 in 5-Axis CNC Milling Machinery",
                "Put to use for 185 days in FY (100% full-year rate applicable)",
                "Normal Depreciation u/s 32(1)(ii) @ 15% = ₹5,25,000",
                "Additional Depreciation u/s 32(1)(iia) @ 20% = ₹7,00,000",
                "Total First-Year Statutory Tax Shield: ₹12,25,000 (Tax saving: ₹3,82,200)"
            ]
        ),
        tax_computation_input={
            "financial_year": "2024-25",
            "assessment_year": "2025-26",
            "regime": "NEW",
            "salary_income": 0.0,
            "business_profession_income": 8500000.0,
            "house_property_income": 0.0,
            "other_sources_income": 50000.0,
            "tds_paid": 650000.0,
            "advance_tax_paid": 1200000.0
        },
        sample_transactions=[
            {
                "id": "TXN-MFG-01",
                "date": "2024-09-12",
                "counterparty": "DMG MORI India Pvt Ltd",
                "amount": 3500000.0,
                "description": "5-Axis High Precision CNC Milling Machine (Installed in Pune Unit)",
                "category": "CAPITAL_ASSET_MACHINERY",
                "section": "Section 32(1)(ii) & Sec 32(1)(iia) Additional Depreciation",
                "tds_rate": 0.1,
                "itc_eligible": True
            },
            {
                "id": "TXN-MFG-02",
                "date": "2024-09-18",
                "counterparty": "Tata Steel Limited",
                "amount": 4200000.0,
                "description": "High tensile alloy steel bars raw material procurement",
                "category": "OFFICE_SUPPLIES",
                "section": "Section 37(1) Raw Material Purchase (S. 194Q TDS @ 0.1%)",
                "tds_rate": 0.1,
                "itc_eligible": True
            }
        ],
        gst_reconciliation_sample=[
            {
                "invoice_number": "DMG-PUNE-449",
                "supplier_name": "DMG MORI India Pvt Ltd",
                "gstin": "27AAACD9911P1Z2",
                "invoice_value": 4130000.0,
                "tax_amount": 630000.0,
                "status": "MATCHED_IN_2B",
                "itc_status": "ELIGIBLE_CAPITAL_GOODS"
            }
        ],
        ai_test_queries=[
            "Can additional depreciation under Section 32(1)(iia) be claimed if the manufacturing firm opts for Section 115BAC?",
            "What happens to the remaining 50% additional depreciation if machinery is put to use for less than 180 days?",
            "Does claiming depreciation on the GST component forfeit Input Tax Credit under Section 16(3) of the CGST Act?"
        ],
        what_if_simulation_input={
            "title": "Machinery Purchase CapEx Tax Shield Evaluation",
            "scenario_type": "CAPITAL_ASSET_PURCHASE",
            "base_income": 8500000.0,
            "parameters": {"asset_cost": 3500000.0, "is_manufacturing": True, "days_used_in_fy": 185}
        }
    ),

    "HNI_INDIVIDUAL": DemoScenarioDetail(
        scenario=DemoScenarioSummary(
            id="HNI_INDIVIDUAL",
            title="HNI Salaried Professional + Capital Gains",
            category="INDIVIDUAL_TAXPAYER",
            target_persona="Salaried Individuals, HNI Investors, Wealth Advisors",
            description="VP of Engineering earning ₹42 Lakhs salary with active equity portfolio sold post-Budget 2024.",
            assessee_name="Vikramaditya Mehta",
            pan="AAAPM8842K",
            gstin="N/A",
            annual_volume="₹42.0 Lakhs Salary + Equity LTCG",
            key_highlights=[
                "Gross Salary Income: ₹42,00,000 (Form 16 Part B)",
                "Standard Deduction under S.16(ia): ₹75,000 (FA 2024 increase)",
                "Listed Equity LTCG u/s 112A: ₹4,80,000 (Sold Oct 2024, post-Budget)",
                "Exemption limit under Section 112A applied: ₹1,25,000",
                "Net LTCG Taxable @ 12.5% on balance ₹3,55,000 = ₹44,375",
                "Section 115BAC New Regime saves ₹1,28,400 over Old Regime"
            ]
        ),
        tax_computation_input={
            "financial_year": "2024-25",
            "assessment_year": "2025-26",
            "regime": "NEW",
            "salary_income": 4200000.0,
            "business_profession_income": 0.0,
            "house_property_income": 0.0,
            "other_sources_income": 45000.0,
            "capital_gains": {
                "stcg_111a_pre_july24": 0.0,
                "stcg_111a_post_july24": 250000.0,
                "ltcg_112a_pre_july24": 0.0,
                "ltcg_112a_post_july24": 480000.0,
                "ltcg_other_property": 0.0,
                "stcg_slab_rate": 0.0
            },
            "tds_paid": 920000.0,
            "advance_tax_paid": 100000.0
        },
        sample_transactions=[
            {
                "id": "TXN-HNI-01",
                "date": "2024-10-01",
                "counterparty": "Google India Pvt Ltd",
                "amount": 350000.0,
                "description": "Monthly Executive Salary Credit after PF & TDS deduction",
                "category": "SALARY_192",
                "section": "Section 192 (Salary TDS)",
                "tds_rate": 30.0,
                "itc_eligible": False
            },
            {
                "id": "TXN-HNI-02",
                "date": "2024-10-18",
                "counterparty": "Zerodha Broking Limited",
                "amount": 480000.0,
                "description": "LTCG on sale of listed equity shares (Holding period > 12 months)",
                "category": "DIVIDEND_INCOME",
                "section": "Section 112A (12.5% on gains exceeding Rs 1.25 Lakhs)",
                "tds_rate": 0.0,
                "itc_eligible": False
            }
        ],
        gst_reconciliation_sample=[],
        ai_test_queries=[
            "What is the new tax rate on listed equity LTCG sold after 23rd July 2024 under Section 112A?",
            "Can I claim Section 80C and Section 80D deductions if I opt for the New Tax Regime under Section 115BAC?",
            "What is the marginal relief on rebate under Section 87A if my total income is ₹7,15,000?"
        ],
        what_if_simulation_input={
            "title": "Old Regime vs New Regime Switch Analysis",
            "scenario_type": "TAX_REGIME_SWITCH",
            "base_income": 4200000.0,
            "parameters": {}
        }
    ),

    "GST_RECONCILIATION": DemoScenarioDetail(
        scenario=DemoScenarioSummary(
            id="GST_RECONCILIATION",
            title="GST 2B vs Purchase Register Reconciler",
            category="GST_COMPLIANCE",
            target_persona="GST Accountants, Tax Auditors, Businesses",
            description="Reconciliation dataset detecting ₹28,000 mismatched ITC and 1 missing supplier invoice under Section 16(2)(aa).",
            assessee_name="Bharat Hardware & Tools Distributors",
            pan="AAACB5566G",
            gstin="27AAACB5566G1Z3",
            annual_volume="10 Invoices • ₹32.5 Lakhs ITC Claim",
            key_highlights=[
                "Total 10 Invoices audited for monthly GSTR-3B preparation",
                "7 Perfect Matches: Auto-approved for ITC under Section 16",
                "2 Value Mismatches: Supplier reported lower taxable value in GSTR-1",
                "1 Missing Invoice: ₹85,000 invoice not uploaded by supplier in GSTR-1",
                "Automated disallowance advice issued to prevent Section 73 notices"
            ]
        ),
        tax_computation_input={
            "financial_year": "2024-25",
            "assessment_year": "2025-26",
            "regime": "NEW",
            "salary_income": 0.0,
            "business_profession_income": 3200000.0,
            "tds_paid": 150000.0,
            "advance_tax_paid": 300000.0
        },
        sample_transactions=[],
        gst_reconciliation_sample=[
            {
                "invoice_number": "INV-BHT-01",
                "supplier_name": "Bosch Power Tools India",
                "gstin": "27AAACB1234D1Z5",
                "invoice_value": 450000.0,
                "tax_amount": 81000.0,
                "status": "MATCHED_IN_2B",
                "itc_status": "ELIGIBLE"
            },
            {
                "invoice_number": "INV-BHT-02",
                "supplier_name": "Stanley Black & Decker India",
                "gstin": "27AAACS9988D1Z9",
                "invoice_value": 320000.0,
                "tax_amount": 57600.0,
                "status": "TAX_AMOUNT_MISMATCH",
                "itc_status": "RESTRICTED_TO_2B_AMOUNT"
            },
            {
                "invoice_number": "INV-BHT-03",
                "supplier_name": "Kirloskar Brothers Limited",
                "gstin": "27AAACK4433P1Z1",
                "invoice_value": 100300.0,
                "tax_amount": 15300.0,
                "status": "MISSING_IN_GSTR_2B",
                "itc_status": "INELIGIBLE_UNDER_SEC_16_2_AA"
            }
        ],
        ai_test_queries=[
            "Can a buyer claim Input Tax Credit if the supplier has not uploaded the invoice in GSTR-1/IFF?",
            "What is the statutory time limit for availing ITC under Section 16(4) of the CGST Act?",
            "Explain the interest liability under Section 50(3) if ineligible ITC is claimed and utilized."
        ],
        what_if_simulation_input={
            "title": "Vendor ITC Risk Provisioning Simulation",
            "scenario_type": "CAPITAL_ASSET_PURCHASE",
            "base_income": 3200000.0,
            "parameters": {"asset_cost": 500000.0, "is_manufacturing": False, "days_used_in_fy": 200}
        }
    )
}

def get_demo_scenarios_list() -> List[DemoScenarioSummary]:
    return [detail.scenario for detail in DEMO_SCENARIOS_DATA.values()]

def get_demo_scenario_by_id(scenario_id: str) -> DemoScenarioDetail:
    if scenario_id in DEMO_SCENARIOS_DATA:
        return DEMO_SCENARIOS_DATA[scenario_id]
    return DEMO_SCENARIOS_DATA["TECH_STARTUP"]
