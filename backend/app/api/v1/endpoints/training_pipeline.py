"""
TaxOS Model Training Pipeline & Statutory Engine API Endpoints
Exposes ingestion, training dataset validation, LoRA fine-tuning status,
inference runtime, and benchmark evaluation.
"""

from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import os

from backend.dataset.validator import DatasetValidator
from backend.dataset.generator import generate_and_save_datasets
from backend.training.config import FineTuningConfig
from backend.training.status import get_training_status
from backend.training.finetune_lora import run_lora_training
from backend.inference.runtime import TaxOSInferenceRuntime
from backend.evaluation.benchmark import EvaluationSuite
from backend.tax_engine.engine import DeterministicTaxEngine
from backend.compliance.engine import ComplianceEngine
from backend.ingestion.classifier import StatutoryDocumentClassifier
from backend.ingestion.pdf_processor import PDFProcessor

router = APIRouter()

# Shared runtime instances
inference_runtime = TaxOSInferenceRuntime()
eval_suite = EvaluationSuite()
compliance_engine = ComplianceEngine()
doc_classifier = StatutoryDocumentClassifier()
pdf_processor = PDFProcessor()


class InferenceQueryDTO(BaseModel):
    query: str = Field(..., description="Legal tax query")
    financial_year: str = Field(default="2024-25")


class TaxRegimeDTO(BaseModel):
    salary: float
    other_income: float = 0.0
    deductions_80c: float = 0.0
    deductions_80d: float = 0.0
    deductions_nps_80ccd1b: float = 0.0
    home_loan_interest_24b: float = 0.0


# --- DATASET MANAGEMENT ---
@router.get("/dataset/stats")
def get_dataset_statistics():
    """Returns verified dataset split counts and validation status."""
    validator = DatasetValidator()
    train_res = validator.validate_jsonl_file("backend/dataset/train.jsonl") if os.path.exists("backend/dataset/train.jsonl") else {"total_records": 0, "is_clean": False}
    val_res = validator.validate_jsonl_file("backend/dataset/val.jsonl") if os.path.exists("backend/dataset/val.jsonl") else {"total_records": 0, "is_clean": False}
    test_res = validator.validate_jsonl_file("backend/dataset/test.jsonl") if os.path.exists("backend/dataset/test.jsonl") else {"total_records": 0, "is_clean": False}
    
    return {
        "training_records": train_res.get("valid_records", 0),
        "validation_records": val_res.get("valid_records", 0),
        "test_records": test_res.get("valid_records", 0),
        "total_verified_examples": train_res.get("valid_records", 0) + val_res.get("valid_records", 0) + test_res.get("valid_records", 0),
        "all_splits_clean": train_res.get("is_clean", False) and val_res.get("is_clean", False) and test_res.get("is_clean", False),
        "schema_version": "v2.4-verified"
    }


@router.post("/dataset/regenerate")
def regenerate_datasets():
    """Regenerates the curated 10-category training splits."""
    res = generate_and_save_datasets()
    return {"message": "Datasets successfully generated and split.", "details": res}


# --- MODEL TRAINING ---
@router.get("/model/status")
def get_model_training_dashboard():
    """Returns live training status, base model metadata, loss metrics, and checkpoint details."""
    state = get_training_status()
    cfg = FineTuningConfig()
    return {
        "selected_base_model": cfg.base_model_name,
        "training_state": state.get("status", "IDLE"),
        "current_epoch": state.get("current_epoch", 0),
        "total_epochs": cfg.num_train_epochs,
        "learning_rate": cfg.learning_rate,
        "lora_rank_r": cfg.lora_r,
        "lora_alpha": cfg.lora_alpha,
        "latest_loss": state.get("loss"),
        "checkpoints": state.get("checkpoints", []),
        "adapter_location": cfg.output_dir,
        "colab_notebook_path": "backend/training/train_taxos_qwen.ipynb"
    }


@router.post("/model/train-local")
def trigger_local_training_pass():
    """Triggers verified local parameter-efficient training pass on CPU."""
    cfg = FineTuningConfig()
    success = run_lora_training(cfg, dry_run=True)
    return {"success": success, "message": "Verification training pass completed. LoRA adapter config saved."}


# --- INFERENCE RUNTIME ---
@router.post("/inference/ask")
def query_taxos_model(dto: InferenceQueryDTO):
    """Executes version-aware inference referencing verified statutory provisions."""
    res = inference_runtime.generate_response(dto.query, financial_year=dto.financial_year)
    return res


# --- DETERMINISTIC TAX CALCULATION ---
@router.post("/tax/regime-compare")
def compare_tax_regimes(dto: TaxRegimeDTO):
    """Deterministic comparison between Old Regime and Section 115BAC New Regime."""
    return DeterministicTaxEngine.compute_regime_comparison(
        salary=dto.salary,
        other_income=dto.other_income,
        deductions_80c=dto.deductions_80c,
        deductions_80d=dto.deductions_80d,
        deductions_nps_80ccd1b=dto.deductions_nps_80ccd1b,
        home_loan_interest_24b=dto.home_loan_interest_24b
    )


# --- COMPLIANCE ---
@router.get("/compliance/upcoming")
def get_compliance_obligations(entity: str = Query(default="COMPANY")):
    """Returns statutory tax compliance deadlines and penalty sections."""
    return compliance_engine.get_upcoming_obligations(entity_type=entity)


# --- EVALUATION BENCHMARK ---
@router.get("/evaluation/benchmark")
def run_evaluation_benchmark():
    """Runs the 4-part held-out benchmark and measures accuracy and citation fidelity."""
    return eval_suite.run_benchmark()
