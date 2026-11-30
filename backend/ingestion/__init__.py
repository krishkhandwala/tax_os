"""
TaxOS Statutory Ingestion Module
"""
from backend.ingestion.schemas import (
    DocumentType,
    TaxDomain,
    VerificationStatus,
    DocumentMetadata,
    ExtractedSection,
    ExtractedSubsection,
    ExtractedClause,
    IngestedDocument
)
from backend.ingestion.classifier import StatutoryDocumentClassifier
from backend.ingestion.section_extractor import StatutorySectionExtractor
from backend.ingestion.pdf_processor import PDFProcessor

__all__ = [
    "DocumentType",
    "TaxDomain",
    "VerificationStatus",
    "DocumentMetadata",
    "ExtractedSection",
    "ExtractedSubsection",
    "ExtractedClause",
    "IngestedDocument",
    "StatutoryDocumentClassifier",
    "StatutorySectionExtractor",
    "PDFProcessor",
]
