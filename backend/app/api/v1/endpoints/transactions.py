from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.schemas.transactions import (
    TransactionItem,
    TransactionClassificationRequest,
    TransactionClassificationResult,
    TransactionImportRequest,
    TransactionImportResponse,
    EntityResolutionMatch
)
from app.services.transactions.intelligence import (
    get_all_transactions,
    classify_financial_transaction,
    import_transactions_batch,
    resolve_entity_profile
)

router = APIRouter()

@router.get("", response_model=List[TransactionItem])
def list_transactions(
    category: Optional[str] = None,
    requires_review: Optional[bool] = None,
    search: Optional[str] = None
):
    """List financial transactions with candidate tax classification, review status, and legal sections."""
    txns = get_all_transactions()
    if category:
        txns = [t for t in txns if t.candidate_category.value == category]
    if requires_review is not None:
        txns = [t for t in txns if t.requires_review == requires_review]
    if search:
        s = search.lower()
        txns = [t for t in txns if s in t.description.lower() or s in t.counterparty.lower()]
    return txns

@router.get("/{txn_id}", response_model=TransactionItem)
def get_transaction_by_id(txn_id: str):
    """Retrieve detailed transaction intelligence record with audit trail."""
    txns = get_all_transactions()
    for t in txns:
        if t.id == txn_id:
            return t
    raise HTTPException(status_code=404, detail="Transaction not found")

@router.post("/classify", response_model=TransactionClassificationResult)
def classify_transaction(req: TransactionClassificationRequest):
    """Real-time neuro-symbolic classification of a transaction text into statutory Indian tax categories."""
    return classify_financial_transaction(
        description=req.description,
        amount=req.amount,
        counterparty=req.counterparty,
        counterparty_gstin=req.counterparty_gstin
    )

@router.post("/import", response_model=TransactionImportResponse)
def import_transactions(req: TransactionImportRequest):
    """Batch import financial records from CSV/Excel registers and run automated categorization."""
    imported = import_transactions_batch(req.transactions)
    review_count = sum(1 for t in imported if t.requires_review)
    total_val = sum(t.amount for t in imported)
    return TransactionImportResponse(
        total_imported=len(imported),
        categorized_count=len(imported),
        requires_review_count=review_count,
        total_amount=total_val,
        transactions=imported
    )

@router.get("/resolve-entity/{counterparty_name}", response_model=EntityResolutionMatch)
def resolve_entity(counterparty_name: str, gstin: Optional[str] = None):
    """Resolve entity profile, verify GSTIN, and calculate vendor tax compliance rating."""
    return resolve_entity_profile(counterparty_name, gstin)
