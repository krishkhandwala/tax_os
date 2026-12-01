"""
TaxOS Dataset Schema and Data Models
Ensures every training record contains complete provenance, version metadata, and review verification.
"""

from typing import List, Optional
from pydantic import BaseModel, Field
from enum import Enum


class TrainingCategory(str, Enum):
    STATUTORY_INTERPRETATION = "statutory_interpretation"
    TAX_QA = "tax_qa"
    NUMERICAL_CALCULATIONS = "numerical_calculations"
    SCENARIO_REASONING = "scenario_based_legal_reasoning"
    COMPLIANCE_QUESTIONS = "compliance_questions"
    EXCEPTION_IDENTIFICATION = "exception_identification"
    CASE_LAW_INTERPRETATION = "case_law_interpretation"
    HISTORICAL_LAW_COMPARISON = "historical_law_comparison"
    CROSS_SECTION_DEPENDENCIES = "cross_section_dependencies"
    TAX_PLANNING = "tax_planning_scenarios"
    MULTI_HOP_GRAPH_SELF_RAG = "multi_hop_graph_self_rag"
    STATUTORY_GRAPH_COMPREHENSION = "statutory_graph_comprehension"
    HALLUCINATION_ABSTENTION = "hallucination_abstention"


class TrainingRecord(BaseModel):
    record_id: str = Field(..., description="Unique alphanumeric identifier (e.g., TAXOS-TRN-0001)")
    category: TrainingCategory
    system_prompt: str
    user_question: str
    assistant_answer: str
    jurisdiction: str = Field(default="India")
    tax_domain: str
    applicable_law_version: str
    financial_year: str
    source_ids: List[str] = Field(..., min_length=1)
    section_references: List[str] = Field(..., min_length=1)
    verification_status: str = Field(default="VERIFIED")
    reviewer: str = Field(default="Lead Tax Architect")
    last_verification_date: str = Field(..., description="YYYY-MM-DD")
