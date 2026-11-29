from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime

class LegalProvisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    act_code: str
    section_number: str
    subsection_number: Optional[str] = None
    clause_number: Optional[str] = None
    title: str
    provision_text: str
    summary: Optional[str] = None
    effective_from: date
    effective_until: Optional[date] = None
    applicable_financial_year: str
    source_url: Optional[str] = None
    verification_status: str

class SectionMappingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    legacy_act_code: str
    legacy_section: str
    new_act_code: str
    new_section: str
    subject: str
    notes: Optional[str] = None
    transitional_rules: Optional[str] = None

class ResearchQueryRequest(BaseModel):
    query: str
    financial_year: Optional[str] = "2024-25"
    domain: Optional[str] = "INCOME_TAX"
    persona_mode: Optional[str] = "CA_ADVISORY"  # CA_ADVISORY, TAXPAYER_ASSISTANT, CORPORATE_COMPLIANCE, LEGISLATIVE_TRANSITION
    ai_model_provider: Optional[str] = "DETERMINISTIC_RULES" # DETERMINISTIC_RULES, GPT_4O, CLAUDE_3_5, GEMINI_1_5, LOCAL_DEEPSEEK_R1
    session_id: Optional[str] = None

class ResearchCitation(BaseModel):
    act: str
    section: str
    official_source: str
    effective_date: str
    verification_status: str
    url: Optional[str] = None
    provision_excerpt: Optional[str] = None

class ResearchQueryResponse(BaseModel):
    session_id: str
    query: str
    persona_mode: str
    ai_model_provider: str
    direct_answer: str
    statutory_analysis: str
    practical_application: Optional[str] = None
    penalty_exposure: Optional[str] = None
    action_items: List[str] = Field(default_factory=list)
    relevant_sections: List[str]
    citations: List[ResearchCitation]
    act_1961_vs_2025_impact: Optional[str] = None
    confidence_score: float
    is_authoritative: bool
    disclaimer: str
