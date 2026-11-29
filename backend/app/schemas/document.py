from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class ExtractedFieldDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    field_key: str
    field_value: str
    raw_text: Optional[str] = None
    confidence: float
    page_number: int
    is_verified_by_user: bool
    verified_value: Optional[str] = None

class DocumentDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    mime_type: str
    file_size_bytes: int
    checksum_sha256: str
    doc_type: str
    financial_year: str
    extraction_status: str
    confidence_score: float
    summary: Optional[str] = None
    created_at: datetime
    extracted_fields: List[ExtractedFieldDTO] = []

class CrossValidationItem(BaseModel):
    parameter: str
    source_doc_a: str
    value_a: float
    source_doc_b: str
    value_b: float
    variance: float
    status: str # "MATCHED", "DISCREPANCY", "CRITICAL_VARIANCE"
    explanation: str

class CrossValidationResponse(BaseModel):
    financial_year: str
    overall_match_status: str
    items: List[CrossValidationItem]
    detected_risks_count: int
    recommendations: List[str]
