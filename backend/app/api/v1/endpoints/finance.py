from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from app.services.reconciliation.finance_reconciler import (
    run_gstr_2b_reconciliation,
    run_tds_26as_reconciliation,
    run_msme_43bh_audit,
    SAMPLE_PURCHASE_REGISTER,
    SAMPLE_GSTR_2B,
    SAMPLE_26AS_REVENUE_DATA
)
from app.services.ai_engine.trainer import predict_statutory_intent, train_tax_domain_model
from app.services.ai_engine.corpus import VAST_STATUTORY_CORPUS, TOTAL_CORPUS_RECORDS

router = APIRouter()

class FinanceAIQueryRequest(BaseModel):
    query: str

class TrainModelRequest(BaseModel):
    epochs: int = 15
    learning_rate: float = 0.01

@router.get("/reconcile-gstr2b")
def get_gstr2b_reconciliation(tolerance: float = 1.0):
    """Run invoice-by-invoice GSTR-2B vs Purchase Register matching under Section 16(2)(aa)."""
    return run_gstr_2b_reconciliation(tolerance=tolerance)

@router.get("/reconcile-26as")
def get_26as_reconciliation():
    """Run Form 26AS Part A TDS credit reconciliation against client billing revenue ledger."""
    return run_tds_26as_reconciliation()

@router.get("/audit-msme-43bh")
def get_msme_43bh_audit(as_of_date: str = "2024-11-20"):
    """Screen vendor payables under Section 43B(h) for payments overdue beyond 45 days."""
    return run_msme_43bh_audit(as_of_date=as_of_date)

@router.post("/ai-advisor")
def consult_finance_ai(req: FinanceAIQueryRequest):
    """Run query against the PyTorch domain model trained on the vast Indian tax corpus."""
    prediction = predict_statutory_intent(req.query)
    return {
        "query": req.query,
        "prediction": prediction,
        "model_architecture": "IndianTaxMultiTaskClassifier (PyTorch)",
        "corpus_trained_on": f"{TOTAL_CORPUS_RECORDS} verified statutory clauses & landmark rulings"
    }

@router.post("/train-model")
def trigger_domain_training(req: TrainModelRequest):
    """Train or fine-tune the PyTorch domain neural network live on the full statutory corpus."""
    result = train_tax_domain_model(epochs=req.epochs, learning_rate=req.learning_rate)
    return result

@router.get("/corpus-stats")
def get_corpus_statistics():
    """Retrieve metadata about the vast Indian tax training corpus."""
    return {
        "total_statutory_clauses": TOTAL_CORPUS_RECORDS,
        "domains_covered": ["Capital Gains", "Section 115BAC", "PGBP Disallowances", "MSME 43B(h)", "GSTR-2B S.16", "Blocked ITC S.17(5)", "TDS Chapter XVII-B", "Supreme Court Precedents"],
        "landmark_cases_included": [
            "Checkmate Services v. CIT (PF/ESI 36(1)(va))",
            "Engineering Analysis v. CIT (Software Royalty S.195)",
            "Godrej & Boyce v. DCIT (Section 14A Cap)",
            "Lovely Exports v. CIT (Share Capital S.68)",
            "Bharti Airtel v. UOI (GSTR-3B vs 2A Rectification)"
        ]
    }
