"""
Cross-Document Reconciliation Matrix.
Reconciles Form 16 vs Form 26AS vs AIS to detect discrepancies,
missing TDS credits, and undeclared income.
"""

from typing import Dict, Any, List
from app.schemas.document import CrossValidationResponse, CrossValidationItem

def reconcile_documents(
    form_16_data: Dict[str, float],
    form_26as_data: Dict[str, float],
    ais_data: Dict[str, float],
    financial_year: str = "2024-25"
) -> CrossValidationResponse:
    items: List[CrossValidationItem] = []
    risks_count = 0
    recommendations: List[str] = []
    
    # 1. Reconcile Salary TDS: Form 16 vs Form 26AS (Part A - Sec 192)
    f16_tds = form_16_data.get("tds_salary", 0.0)
    f26_tds = form_26as_data.get("tds_salary", 0.0)
    tds_diff = round(abs(f16_tds - f26_tds), 2)
    
    if tds_diff == 0.0:
        tds_status = "MATCHED"
        tds_exp = "Form 16 TDS perfectly matches Form 26AS Part A (Section 192)."
    elif tds_diff <= 10.0:
        tds_status = "MATCHED"
        tds_exp = f"Minor rounding difference of Rs {tds_diff:,.2f} between Form 16 and 26AS."
    elif f16_tds > f26_tds:
        tds_status = "CRITICAL_VARIANCE"
        risks_count += 1
        tds_exp = (
            f"Employer deducted Rs {f16_tds:,.2f} as per Form 16, but only Rs {f26_tds:,.2f} is deposited in Form 26AS. "
            f"Unmatched credit of Rs {tds_diff:,.2f} will lead to CPC demand notice if claimed."
        )
        recommendations.append("Request employer to file revised Form 24Q quarterly return to rectify Form 26AS TDS credit.")
    else:
        tds_status = "DISCREPANCY"
        risks_count += 1
        tds_exp = f"Form 26AS reflects higher TDS credit (Rs {f26_tds:,.2f}) than Form 16 (Rs {f16_tds:,.2f})."
        
    items.append(CrossValidationItem(
        parameter="Salary TDS Credit (Section 192)",
        source_doc_a="Form 16 (Part A)",
        value_a=f16_tds,
        source_doc_b="Form 26AS (Part A)",
        value_b=f26_tds,
        variance=tds_diff,
        status=tds_status,
        explanation=tds_exp
    ))
    
    # 2. Reconcile Gross Salary: Form 16 vs AIS
    f16_salary = form_16_data.get("gross_salary", 0.0)
    ais_salary = ais_data.get("salary_income", 0.0)
    sal_diff = round(abs(f16_salary - ais_salary), 2)
    
    if sal_diff == 0.0:
        sal_status = "MATCHED"
        sal_exp = "Gross salary reported by employer matches AIS records."
    elif sal_diff <= 100.0:
        sal_status = "MATCHED"
        sal_exp = f"Acceptable variance of Rs {sal_diff:,.2f} in gross salary reporting."
    else:
        sal_status = "DISCREPANCY"
        risks_count += 1
        sal_exp = f"Discrepancy of Rs {sal_diff:,.2f} between Form 16 salary (Rs {f16_salary:,.2f}) and AIS (Rs {ais_salary:,.2f})."
        recommendations.append("Check AIS feedback mechanism to verify if employer submitted multiple quarterly updates.")
        
    items.append(CrossValidationItem(
        parameter="Gross Salary Income",
        source_doc_a="Form 16 (Part B)",
        value_a=f16_salary,
        source_doc_b="AIS (S-01)",
        value_b=ais_salary,
        variance=sal_diff,
        status=sal_status,
        explanation=sal_exp
    ))
    
    # 3. Interest Income from Banks & Deposits: Form 26AS vs AIS
    f26_int = form_26as_data.get("interest_income", 0.0)
    ais_int = ais_data.get("interest_income", 0.0)
    int_diff = round(abs(f26_int - ais_int), 2)
    
    if int_diff == 0.0:
        int_status = "MATCHED"
        int_exp = "Interest income aligns across Form 26AS and AIS."
    elif ais_int > f26_int:
        int_status = "DISCREPANCY"
        risks_count += 1
        int_exp = (
            f"AIS reflects Rs {ais_int:,.2f} interest (including non-TDS savings interest), whereas Form 26AS only captures "
            f"TDS-deducted interest of Rs {f26_int:,.2f}. Assessee must report the higher AIS figure under Other Sources."
        )
        recommendations.append("Report full AIS interest income under 'Income from Other Sources' to prevent Section 143(1)(a) adjustment.")
    else:
        int_status = "MATCHED"
        int_exp = "Interest income adequately accounted for."
        
    items.append(CrossValidationItem(
        parameter="Interest Income (Savings & Term Deposits)",
        source_doc_a="Form 26AS (Part A1/A2)",
        value_a=f26_int,
        source_doc_b="AIS (S-02)",
        value_b=ais_int,
        variance=int_diff,
        status=int_status,
        explanation=int_exp
    ))
    
    overall = "HEALTHY" if risks_count == 0 else ("ACTION_REQUIRED" if risks_count <= 2 else "CRITICAL_ATTENTION")
    
    return CrossValidationResponse(
        financial_year=financial_year,
        overall_match_status=overall,
        items=items,
        detected_risks_count=risks_count,
        recommendations=recommendations
    )
