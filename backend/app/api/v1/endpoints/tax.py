from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.user import User
from app.models.computation import TaxComputation, CalculationLineItem, TaxRegime
from app.schemas.computation import (
    IncomeTaxComputeRequest,
    TaxComputationResult,
    RegimeComparisonResponse,
    CapitalGainsInput
)
from app.services.computation.calculator import compute_tax, compare_regimes
from app.services.computation.capital_gains import compute_capital_gains_tax
from app.services.computation.rules import get_rules_for_fy

router = APIRouter()

@router.post("/income/compute", response_model=TaxComputationResult)
def calculate_income_tax(
    req: IncomeTaxComputeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = compute_tax(req)
    
    # Save calculation to active user organisation
    membership = current_user.memberships[0] if current_user.memberships else None
    if membership:
        computation = TaxComputation(
            organisation_id=membership.organisation_id,
            created_by_user_id=current_user.id,
            financial_year=result.financial_year,
            assessment_year=result.assessment_year,
            selected_regime=TaxRegime[result.regime],
            gross_total_income=result.gross_total_income,
            total_deductions=result.total_deductions_chapter_via + result.standard_deduction,
            taxable_income=result.taxable_income,
            base_tax_liability=result.base_tax,
            rebate_87a=result.rebate_87a,
            tax_after_rebate=result.tax_after_rebate,
            surcharge=result.surcharge,
            marginal_relief=result.marginal_relief,
            health_and_education_cess=result.cess,
            total_tax_liability=result.total_tax_liability,
            prepaid_taxes=result.prepaid_taxes,
            net_tax_or_refund=result.net_tax_or_refund,
            computation_breakdown=result.model_dump(),
            statutory_notes=result.statutory_governance
        )
        db.add(computation)
        db.commit()
        db.refresh(computation)
        result.id = computation.id
        
    return result

@router.post("/income/compare-regimes", response_model=RegimeComparisonResponse)
def compare_tax_regimes(
    req: IncomeTaxComputeRequest,
    current_user: User = Depends(get_current_user)
):
    return compare_regimes(req)

@router.post("/capital-gains/compute")
def calculate_capital_gains(
    cg_input: CapitalGainsInput,
    financial_year: str = "2024-25",
    current_user: User = Depends(get_current_user)
):
    rules = get_rules_for_fy(financial_year)
    return compute_capital_gains_tax(cg_input, rules)

@router.get("/computations")
def list_computations(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    membership = current_user.memberships[0] if current_user.memberships else None
    if not membership:
        return []
    records = db.query(TaxComputation).filter(
        TaxComputation.organisation_id == membership.organisation_id
    ).order_by(TaxComputation.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": r.id,
            "financial_year": r.financial_year,
            "assessment_year": r.assessment_year,
            "regime": r.selected_regime.value,
            "gross_total_income": float(r.gross_total_income),
            "taxable_income": float(r.taxable_income),
            "total_tax_liability": float(r.total_tax_liability),
            "net_tax_or_refund": float(r.net_tax_or_refund),
            "created_at": r.created_at
        }
        for r in records
    ]
