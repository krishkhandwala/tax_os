"""
Legislative Amendment Tracker Engine.
Tracks statutory amendments across Finance Acts, notifications, and CBDT/CBIC circulars
with pre/post comparison and operational impact assessments.
"""

from typing import List, Dict, Any
import uuid
from app.schemas.amendments import AmendmentTimelineResponse, AmendmentItem

STATUTORY_AMENDMENTS: List[AmendmentItem] = [
    AmendmentItem(
        id=str(uuid.uuid4()),
        section_number="Section 112A",
        act_name="Income-tax Act, 1961",
        amending_act="Finance (No. 2) Act, 2024",
        nature="SUBSTITUTION",
        pre_amendment_summary="Long-term capital gains on listed equity shares and equity mutual funds were taxed at 10% on gains exceeding Rs 1,00,000 per financial year.",
        post_amendment_summary="LTCG tax rate increased to 12.5% for transfers on or after July 23, 2024. Statutory exemption limit expanded to Rs 1,25,000 per financial year.",
        effective_date="2024-07-23",
        impact_level="HIGH",
        operational_impact="Requires all portfolio statements to bifurcate transactions executed before and after July 23, 2024. Tax computation engine automatically applies 12.5% post-cutoff.",
        circular_reference="Gazette Notification No. 22/2024; CBDT Circular 12/2024"
    ),
    AmendmentItem(
        id=str(uuid.uuid4()),
        section_number="Section 111A",
        act_name="Income-tax Act, 1961",
        amending_act="Finance (No. 2) Act, 2024",
        nature="SUBSTITUTION",
        pre_amendment_summary="Short-term capital gains on STT-paid listed equity shares and equity mutual funds were taxed at a flat rate of 15%.",
        post_amendment_summary="STCG tax rate increased from 15% to 20% for transfers effected on or after July 23, 2024.",
        effective_date="2024-07-23",
        impact_level="HIGH",
        operational_impact="Short-term trading profits post-cutoff attract 33.3% higher base tax liability. Advance tax installments must reflect 20% rate.",
        circular_reference="Finance (No. 2) Act, 2024 Section 32"
    ),
    AmendmentItem(
        id=str(uuid.uuid4()),
        section_number="Section 16(ia) & 115BAC",
        act_name="Income-tax Act, 1961",
        amending_act="Finance (No. 2) Act, 2024",
        nature="MODIFICATION",
        pre_amendment_summary="Standard deduction for salaried individuals under the New Tax Regime was Rs 50,000.",
        post_amendment_summary="Standard deduction under Section 115BAC increased to Rs 75,000. Family pension deduction under Section 57(iia) increased from Rs 15,000 to Rs 25,000.",
        effective_date="2024-04-01",
        impact_level="MEDIUM",
        operational_impact="Increases tax-free salary threshold to Rs 7,75,000 (after 87A rebate) under the New Regime. Benefits 40+ million salaried taxpayers.",
        circular_reference="Finance (No. 2) Act, 2024 Section 6"
    ),
    AmendmentItem(
        id=str(uuid.uuid4()),
        section_number="Section 115BAC(1A) Slabs",
        act_name="Income-tax Act, 1961",
        amending_act="Finance (No. 2) Act, 2024",
        nature="MODIFICATION",
        pre_amendment_summary="Slabs: 0-3L (Nil), 3-6L (5%), 6-9L (10%), 9-12L (15%), 12-15L (20%), >15L (30%).",
        post_amendment_summary="Revised Slabs: 0-3L (Nil), 3-7L (5%), 7-10L (10%), 10-12L (15%), 12-15L (20%), >15L (30%).",
        effective_date="2024-04-01",
        impact_level="HIGH",
        operational_impact="Tax slab of 5% expanded from Rs 6 Lakh to Rs 7 Lakh, resulting in direct tax savings of Rs 17,500 for middle-income taxpayers.",
        circular_reference="Finance (No. 2) Act, 2024 Section 28"
    ),
    AmendmentItem(
        id=str(uuid.uuid4()),
        section_number="Section 16(4) Amnesty",
        act_name="Central Goods and Services Tax Act, 2017",
        amending_act="Finance (No. 2) Act, 2024",
        nature="INSERTION",
        pre_amendment_summary="Strict deadline of 30th November following the end of financial year to claim ITC under Section 16(4). Late claims faced denial.",
        post_amendment_summary="Inserted Section 16(5) & 16(6) granting statutory relaxation to claim ITC for FY 2017-18 through 2020-21 in returns filed up to November 30, 2021.",
        effective_date="2017-07-01 (Retrospective)",
        impact_level="HIGH",
        operational_impact="Prevents and settles litigations/demand notices under Section 73/74 regarding delayed ITC claims for initial GST rollout years.",
        circular_reference="CBIC Circular No. 237/31/2024-GST"
    )
]

def get_amendments_timeline() -> AmendmentTimelineResponse:
    return AmendmentTimelineResponse(
        total_amendments=len(STATUTORY_AMENDMENTS),
        tracked_fiscal_years=["2023-24", "2024-25", "2025-26"],
        amendments=STATUTORY_AMENDMENTS
    )
