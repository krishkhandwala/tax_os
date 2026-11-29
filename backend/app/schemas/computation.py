from typing import Optional, Dict, List, Any
from pydantic import BaseModel, Field

class CapitalGainsInput(BaseModel):
    stcg_111a_pre_july24: float = Field(default=0.0, description="STCG u/s 111A before 23-Jul-2024 (15%)")
    stcg_111a_post_july24: float = Field(default=0.0, description="STCG u/s 111A on/after 23-Jul-2024 (20%)")
    ltcg_112a_pre_july24: float = Field(default=0.0, description="LTCG u/s 112A before 23-Jul-2024 (10%)")
    ltcg_112a_post_july24: float = Field(default=0.0, description="LTCG u/s 112A on/after 23-Jul-2024 (12.5%)")
    ltcg_other_property: float = Field(default=0.0, description="LTCG unlisted/immovable property")
    stcg_slab_rate: float = Field(default=0.0, description="STCG taxable at normal slab rates")

class DeductionsInput(BaseModel):
    section_80c: float = Field(default=0.0, description="PF, PPF, ELSS, Life Insurance (Max 1.5 Lakhs)")
    section_80d_self: float = Field(default=0.0, description="Health insurance for self/family (Max 25k/50k)")
    section_80d_parents: float = Field(default=0.0, description="Health insurance for parents (Max 25k/50k)")
    section_80ccd_1b: float = Field(default=0.0, description="NPS employee contribution (Max 50k)")
    section_80ccd_2: float = Field(default=0.0, description="Employer NPS contribution (eligible in both regimes)")
    section_24b_home_loan_interest: float = Field(default=0.0, description="Self occupied house loan interest (Max 2 Lakhs Old Regime)")
    section_80tta_ttb: float = Field(default=0.0, description="Savings bank interest deduction (Max 10k/50k)")
    section_80g_donations: float = Field(default=0.0, description="Charitable donations")
    other_chapter_via: float = Field(default=0.0, description="Other Chapter VI-A deductions")

class IncomeTaxComputeRequest(BaseModel):
    financial_year: str = Field(default="2024-25", description="FY: 2024-25 or 2025-26")
    assessment_year: Optional[str] = None
    regime: str = Field(default="NEW", description="'OLD' or 'NEW'")
    salary_income: float = Field(default=0.0, description="Gross salary from Form 16")
    house_property_income: float = Field(default=0.0, description="Income or Loss from House Property")
    business_profession_income: float = Field(default=0.0, description="PGBP taxable profits")
    other_sources_income: float = Field(default=0.0, description="Interest, dividends, family pension")
    capital_gains: CapitalGainsInput = Field(default_factory=CapitalGainsInput)
    deductions: DeductionsInput = Field(default_factory=DeductionsInput)
    tds_paid: float = Field(default=0.0, description="TDS from 26AS / Form 16")
    tcs_paid: float = Field(default=0.0, description="TCS credits")
    advance_tax_paid: float = Field(default=0.0, description="Advance tax installments")

class TaxSlabBreakdown(BaseModel):
    slab_range: str
    taxable_in_slab: float
    rate_percent: float
    tax_amount: float

class CalculationItemResponse(BaseModel):
    category: str
    head_of_income: str
    amount: float
    legal_section: Optional[str] = None
    notes: Optional[str] = None

class TaxComputationResult(BaseModel):
    id: Optional[str] = None
    financial_year: str
    assessment_year: str
    regime: str
    gross_total_income: float
    standard_deduction: float
    total_deductions_chapter_via: float
    taxable_income: float
    tax_on_special_rates: float
    tax_on_slab_rates: float
    base_tax: float
    rebate_87a: float
    tax_after_rebate: float
    surcharge: float
    marginal_relief: float
    cess: float
    total_tax_liability: float
    prepaid_taxes: float
    net_tax_or_refund: float
    is_refund: bool
    slab_breakdown: List[TaxSlabBreakdown]
    line_items: List[CalculationItemResponse]
    statutory_governance: str

class RegimeComparisonResponse(BaseModel):
    financial_year: str
    assessment_year: str
    recommended_regime: str
    tax_savings_amount: float
    old_regime_result: TaxComputationResult
    new_regime_result: TaxComputationResult
    key_comparison_notes: List[str]
