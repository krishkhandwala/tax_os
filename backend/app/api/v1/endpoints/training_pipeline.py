"""
TaxOS Model Training Pipeline & Statutory Engine API Endpoints (v2)
Exposes dataset generation/validation, live neural Qwen2.5+PEFT loading,
Kaggle cloud GPU training push, inference runtime, and evaluation benchmark.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import os

from backend.dataset.validator import DatasetValidator
from backend.dataset.graph_self_rag_dataset import build_graph_self_rag_datasets
from backend.training.config import FineTuningConfig
from backend.training.status import get_training_status
from backend.training.finetune_lora import run_lora_training
from backend.training.kaggle_manager import push_notebook_to_kaggle
from backend.evaluation.benchmark import EvaluationSuite
from backend.tax_engine.engine import DeterministicTaxEngine
from backend.compliance.engine import ComplianceEngine
from app.api.v1.endpoints.graph_rag import neural_runtime

router = APIRouter()

eval_suite = EvaluationSuite()
compliance_engine = ComplianceEngine()


class InferenceQueryDTO(BaseModel):
    query: str = Field(..., description="Legal tax query")
    financial_year: str = Field(default="2024-25")
    use_neural_model: bool = Field(default=False, description="Run live Qwen2.5+PEFT neural weights")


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
    """Returns verified Graph-SelfRAG dataset split counts and validation status."""
    validator = DatasetValidator()
    train_res = validator.validate_jsonl_file("backend/dataset/train.jsonl") if os.path.exists("backend/dataset/train.jsonl") else {"valid_records": 0, "is_clean": False}
    val_res = validator.validate_jsonl_file("backend/dataset/val.jsonl") if os.path.exists("backend/dataset/val.jsonl") else {"valid_records": 0, "is_clean": False}
    test_res = validator.validate_jsonl_file("backend/dataset/test.jsonl") if os.path.exists("backend/dataset/test.jsonl") else {"valid_records": 0, "is_clean": False}

    return {
        "training_records": train_res.get("valid_records", 0),
        "validation_records": val_res.get("valid_records", 0),
        "test_records": test_res.get("valid_records", 0),
        "total_verified_examples": train_res.get("valid_records", 0) + val_res.get("valid_records", 0) + test_res.get("valid_records", 0),
        "all_splits_clean": train_res.get("is_clean", False) and val_res.get("is_clean", False) and test_res.get("is_clean", False),
        "schema_version": "v3.0-graph-selfrag-verified"
    }


@router.post("/dataset/regenerate")
def regenerate_datasets():
    """Regenerates the 144+ record Graph-Aware Self-RAG fine-tuning dataset splits."""
    res = build_graph_self_rag_datasets()
    return {"message": "Graph-SelfRAG datasets regenerated cleanly.", "details": res}


# --- MODEL TRAINING & LIVE NEURAL LOADING ---
@router.get("/model/status")
def get_model_training_dashboard():
    """Returns live training status, DoRA/LoRA config, real adapter status, and neural memory state."""
    state = get_training_status()
    cfg = FineTuningConfig()
    rt_status = neural_runtime.get_runtime_status()
    return {
        "selected_base_model": cfg.base_model_name,
        "adapter_architecture": f"{'DoRA' if cfg.use_dora else 'LoRA'} (r={cfg.lora_r}, alpha={cfg.lora_alpha})",
        "training_state": state.get("status", "IDLE"),
        "current_epoch": state.get("current_epoch", 0),
        "total_epochs": cfg.num_train_epochs,
        "learning_rate": cfg.learning_rate,
        "lora_rank_r": cfg.lora_r,
        "lora_alpha": cfg.lora_alpha,
        "use_dora": cfg.use_dora,
        "latest_loss": state.get("loss"),
        "checkpoints": state.get("checkpoints", []),
        "adapter_location": cfg.output_dir,
        "adapter_present_on_disk": rt_status["adapter_loaded"],
        "neural_weights_in_memory": rt_status["neural_weights_in_memory"],
        "device": rt_status["device"],
        "training_metrics": rt_status.get("training_metrics"),
        "colab_notebook_path": "backend/training/train_taxos_qwen.ipynb"
    }


@router.post("/model/load-neural")
def load_neural_model_into_memory():
    """Loads the real Qwen2.5 foundation model + trained PEFT adapter weights into RAM for live inference."""
    return neural_runtime.load_neural_model()


@router.post("/model/train-local")
def trigger_local_training_pass():
    """Triggers verified local pre-flight training pass."""
    cfg = FineTuningConfig()
    success = run_lora_training(cfg, dry_run=True)
    return {"success": success, "message": "Verification training pass completed."}


@router.post("/model/push-kaggle")
def push_training_to_kaggle_gpu():
    """Pushes the updated real SFT DoRA/LoRA notebook directly to Kaggle 2x T4 GPU."""
    try:
        res = push_notebook_to_kaggle()
        return {"success": True, "kaggle_response": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kaggle push failed: {e}")


# --- INFERENCE RUNTIME ---
@router.post("/inference/ask")
def query_taxos_model(dto: InferenceQueryDTO):
    """Executes Graph-SelfRAG inference via KùzuDB + HippoRAG + Trained Neural Model."""
    return neural_runtime.generate_response(
        dto.query,
        financial_year=dto.financial_year,
        use_neural_model=dto.use_neural_model
    )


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
    """Runs the held-out benchmark measuring accuracy, citation fidelity, and abstention."""
    return eval_suite.run_benchmark()
