"""
TaxOS Dataset Validator
Validates JSONL dataset integrity against strict statutory and schema constraints.
"""

import json
from typing import Dict, Any, List, Tuple
from pydantic import ValidationError
from backend.dataset.schema import TrainingRecord


class DatasetValidator:
    """Validates training datasets for schema conformity, uniqueness, and verification status."""

    def __init__(self, require_verified: bool = True):
        self.require_verified = require_verified

    def validate_record(self, raw_data: Dict[str, Any], seen_ids: set) -> Tuple[bool, List[str]]:
        errors: List[str] = []
        rec_id = raw_data.get("record_id", "")

        if not rec_id:
            errors.append("Missing 'record_id'")
        elif rec_id in seen_ids:
            errors.append(f"Duplicate record_id '{rec_id}'")
        else:
            seen_ids.add(rec_id)

        try:
            record = TrainingRecord(**raw_data)
        except ValidationError as e:
            errors.extend([f"Pydantic Validation Error: {err['msg']} in {err['loc']}" for err in e.errors()])
            return False, errors

        # Verification check
        if self.require_verified and record.verification_status != "VERIFIED":
            errors.append(f"Record {rec_id} has unverified status: '{record.verification_status}'")

        # Source reference check
        if not record.source_ids:
            errors.append(f"Record {rec_id} must have at least one source_id")
        if not record.section_references:
            errors.append(f"Record {rec_id} must have at least one section_reference")

        # Non-empty message checks
        if len(record.user_question.strip()) < 10:
            errors.append(f"Record {rec_id} user_question is too brief (< 10 chars)")
        if len(record.assistant_answer.strip()) < 20:
            errors.append(f"Record {rec_id} assistant_answer is too brief (< 20 chars)")

        return len(errors) == 0, errors

    def validate_jsonl_file(self, filepath: str) -> Dict[str, Any]:
        seen_ids = set()
        total_records = 0
        valid_records = 0
        all_errors: List[Dict[str, Any]] = []

        with open(filepath, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                total_records += 1
                try:
                    raw_data = json.loads(line)
                except json.JSONDecodeError as jde:
                    all_errors.append({"line": line_no, "errors": [f"Invalid JSON: {str(jde)}"]})
                    continue

                is_valid, errs = self.validate_record(raw_data, seen_ids)
                if is_valid:
                    valid_records += 1
                else:
                    all_errors.append({"line": line_no, "record_id": raw_data.get("record_id"), "errors": errs})

        return {
            "filepath": filepath,
            "total_records": total_records,
            "valid_records": valid_records,
            "is_clean": len(all_errors) == 0,
            "error_count": len(all_errors),
            "errors": all_errors[:20]  # sample of first 20 errors
        }
