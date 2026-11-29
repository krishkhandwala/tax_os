# TaxOS Database Schema Specification

## Overview
The TaxOS database is structured as a normalized relational schema supporting multi-tenancy, strict data isolation, full calculation lineage, legal knowledge indexing, document tracking, and audit trail maintenance.

## Core Entities

### 1. Identity & Tenancy
- **`organisations`**:
  - `id`: UUID (Primary Key)
  - `name`: String(255)
  - `pan`: String(10), Unique
  - `gstin`: String(15), Nullable
  - `org_type`: Enum (`INDIVIDUAL`, `PROPRIETORSHIP`, `FIRM`, `LLP`, `PRIVATE_LIMITED`, `PUBLIC_LIMITED`, `TRUST`)
  - `created_at`, `updated_at`: DateTime
- **`users`**:
  - `id`: UUID (Primary Key)
  - `email`: String(255), Unique, Indexed
  - `hashed_password`: String(255)
  - `full_name`: String(255)
  - `phone`: String(20), Nullable
  - `is_active`: Boolean, Default True
  - `is_verified`: Boolean, Default False
  - `created_at`, `updated_at`: DateTime
- **`organisation_members`**:
  - `id`: UUID (PK)
  - `organisation_id`: UUID (FK -> organisations.id, ondelete CASCADE)
  - `user_id`: UUID (FK -> users.id, ondelete CASCADE)
  - `role`: Enum (`ADMIN`, `CA`, `CONSULTANT`, `REVIEWER`, `CLIENT`)
  - Unique constraint on `(organisation_id, user_id)`

### 2. Legal Knowledge Base
- **`legal_acts`**:
  - `id`: UUID (PK)
  - `code`: String(50), Unique (e.g., `ITA_1961`, `ITA_2025`, `CGST_2017`)
  - `name`: String(255)
  - `jurisdiction`: String(50)
  - `enactment_year`: Integer
- **`legal_provisions`**:
  - `id`: UUID (PK)
  - `act_id`: UUID (FK -> legal_acts.id)
  - `section_number`: String(50), Indexed
  - `subsection_number`: String(50), Nullable
  - `clause_number`: String(50), Nullable
  - `title`: String(255)
  - `provision_text`: Text
  - `summary`: Text
  - `effective_from`: Date
  - `effective_until`: Date, Nullable
  - `applicable_financial_year`: String(20)
  - `source_url`: String(500)
  - `verification_status`: Enum (`VERIFIED_GAZETTE`, `CIRCULAR_BACKED`, `PENDING_REVIEW`)
- **`section_mappings`**:
  - `id`: UUID (PK)
  - `legacy_act`: String(50) (e.g., `ITA_1961`)
  - `legacy_section`: String(50)
  - `new_act`: String(50) (e.g., `ITA_2025`)
  - `new_section`: String(50)
  - `notes`: Text
  - `transitional_provision`: String(255)
- **`legal_amendments`**:
  - `id`: UUID (PK)
  - `provision_id`: UUID (FK -> legal_provisions.id)
  - `amending_act`: String(255) (e.g., `Finance (No. 2) Act, 2024`)
  - `nature_of_amendment`: Enum (`INSERTION`, `SUBSTITUTION`, `OMISSION`, `MODIFICATION`)
  - `pre_amendment_text`: Text
  - `post_amendment_text`: Text
  - `effective_date`: Date
  - `circular_reference`: String(255)

### 3. Deterministic Tax Computation
- **`tax_rule_versions`**:
  - `id`: UUID (PK)
  - `financial_year`: String(20) (e.g., `2024-25`)
  - `assessment_year`: String(20) (e.g., `2025-26`)
  - `regime`: Enum (`OLD`, `NEW`)
  - `rules_config`: JSONB
- **`tax_computations`**:
  - `id`: UUID (PK)
  - `organisation_id`: UUID (FK -> organisations.id)
  - `created_by_user_id`: UUID (FK -> users.id)
  - `financial_year`: String(20)
  - `assessment_year`: String(20)
  - `selected_regime`: Enum (`OLD`, `NEW`)
  - `gross_total_income`: Numeric(15, 2)
  - `total_deductions`: Numeric(15, 2)
  - `taxable_income`: Numeric(15, 2)
  - `total_tax_payable`: Numeric(15, 2)
  - `rebate_87a`: Numeric(15, 2)
  - `surcharge`: Numeric(15, 2)
  - `cess`: Numeric(15, 2)
  - `tds_tcs_credit`: Numeric(15, 2)
  - `net_tax_or_refund`: Numeric(15, 2)
  - `computation_summary`: JSONB (full formula and breakdown tree)
  - `created_at`: DateTime
- **`calculation_line_items`**:
  - `id`: UUID (PK)
  - `computation_id`: UUID (FK -> tax_computations.id, ondelete CASCADE)
  - `category`: String(100) (e.g., `SALARY_STANDARD_DEDUCTION`, `80C_PPF`, `STCG_111A`)
  - `head_of_income`: String(50)
  - `amount`: Numeric(15, 2)
  - `legal_section`: String(50)
  - `calculation_notes`: Text

### 4. Document Intelligence
- **`tax_documents`**:
  - `id`: UUID (PK)
  - `organisation_id`: UUID (FK -> organisations.id)
  - `uploaded_by`: UUID (FK -> users.id)
  - `filename`: String(255)
  - `file_path`: String(500)
  - `mime_type`: String(100)
  - `file_size`: Integer
  - `checksum_sha256`: String(64)
  - `doc_type`: Enum (`FORM_16`, `FORM_26AS`, `AIS`, `SALARY_SLIP`, `BANK_STATEMENT`, `GST_INVOICE`, `TAX_NOTICE`, `OTHER`)
  - `financial_year`: String(20)
  - `extraction_status`: Enum (`PENDING`, `PROCESSING`, `EXTRACTED`, `FAILED`, `VERIFIED`)
  - `confidence_score`: Float
  - `created_at`: DateTime
- **`extracted_fields`**:
  - `id`: UUID (PK)
  - `document_id`: UUID (FK -> tax_documents.id, ondelete CASCADE)
  - `field_key`: String(100)
  - `field_value`: String(500)
  - `raw_value`: Text
  - `confidence`: Float
  - `page_number`: Integer
  - `bounding_box`: JSONB
  - `is_verified_by_user`: Boolean, Default False

### 5. GST Reconciliation
- **`gst_invoices`**:
  - `id`: UUID (PK)
  - `organisation_id`: UUID (FK -> organisations.id)
  - `source`: Enum (`PURCHASE_REGISTER`, `GSTR_2B`, `SALES_REGISTER`, `GSTR_1`)
  - `supplier_gstin`: String(15)
  - `supplier_name`: String(255)
  - `invoice_number`: String(50)
  - `invoice_date`: Date
  - `invoice_value`: Numeric(15, 2)
  - `taxable_value`: Numeric(15, 2)
  - `igst_amount`: Numeric(15, 2)
  - `cgst_amount`: Numeric(15, 2)
  - `sgst_amount`: Numeric(15, 2)
  - `itc_eligibility`: Enum (`ELIGIBLE`, `INELIGIBLE`, `BLOCKED_17_5`, `RCM`)
  - `match_status`: Enum (`UNMATCHED`, `MATCHED_EXACT`, `MATCHED_WITH_TOLERANCE`, `VALUE_MISMATCH`, `DATE_MISMATCH`)
  - `reconciliation_id`: UUID, Nullable

### 6. Audit, Risk & Research
- **`audit_findings`**:
  - `id`: UUID (PK)
  - `organisation_id`: UUID (FK -> organisations.id)
  - `rule_code`: String(50)
  - `title`: String(255)
  - `description`: Text
  - `severity`: Enum (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFORMATIONAL`)
  - `financial_year`: String(20)
  - `statutory_section`: String(50)
  - `discrepancy_amount`: Numeric(15, 2), Nullable
  - `remediation_protocol`: Text
  - `status`: Enum (`OPEN`, `ACKNOWLEDGED`, `RESOLVED`, `DISMISSED`)
- **`research_sessions`**:
  - `id`: UUID (PK)
  - `organisation_id`: UUID (FK -> organisations.id)
  - `user_id`: UUID (FK -> users.id)
  - `title`: String(255)
  - `created_at`: DateTime
- **`research_messages`**:
  - `id`: UUID (PK)
  - `session_id`: UUID (FK -> research_sessions.id, ondelete CASCADE)
  - `role`: Enum (`USER`, `ASSISTANT`, `SYSTEM`)
  - `content`: Text
  - `structured_payload`: JSONB (answers, citations, statutory sections, confidence)
  - `created_at`: DateTime
