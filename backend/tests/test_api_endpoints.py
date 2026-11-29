import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "TaxOS" in data["service"]

def _get_demo_token() -> str:
    response = client.post("/api/v1/auth/login", json={
        "email": "ca.admin@taxos.in",
        "password": "TaxOS@2025!"
    })
    return response.json()["access_token"]

def test_auth_login_with_demo_credentials():
    response = client.post("/api/v1/auth/login", json={
        "email": "ca.admin@taxos.in",
        "password": "TaxOS@2025!"
    })
    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data
    assert token_data["email"] == "ca.admin@taxos.in"

def test_income_tax_compute_api():
    # Login first
    token = _get_demo_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post(
        "/api/v1/tax/income/compute",
        headers=headers,
        json={
            "financial_year": "2024-25",
            "regime": "NEW",
            "salary_income": 1200000.0,
            "other_sources_income": 35000.0,
            "tds_paid": 60000.0
        }
    )
    assert response.status_code == 200
    calc = response.json()
    assert calc["regime"] == "NEW"
    assert calc["standard_deduction"] == 75000.0
    assert calc["gross_total_income"] == 1160000.0
    assert calc["total_tax_liability"] > 0

def test_research_query_api():
    token = _get_demo_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post(
        "/api/v1/research/query",
        headers=headers,
        json={
            "query": "What is the tax rate on LTCG under Section 112A?",
            "financial_year": "2024-25"
        }
    )
    assert response.status_code == 200
    res = response.json()
    assert "12.5%" in res["direct_answer"]
    assert len(res["citations"]) > 0

def test_gst_reconciliation_api():
    token = _get_demo_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    # Fetch sample data first
    sample_res = client.get("/api/v1/gst/sample-data")
    assert sample_res.status_code == 200
    sample_data = sample_res.json()
    
    # Reconcile
    rec_res = client.post(
        "/api/v1/gst/reconcile",
        headers=headers,
        json=sample_data
    )
    assert rec_res.status_code == 200
    rec = rec_res.json()
    assert rec["matched_count"] >= 1
    assert rec["eligible_itc_claimable"] > 0

def test_compliance_and_amendments_api():
    token = _get_demo_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    task_res = client.get("/api/v1/compliance/tasks", headers=headers)
    assert task_res.status_code == 200
    assert len(task_res.json()) > 0
    
    amend_res = client.get("/api/v1/amendments/timeline")
    assert amend_res.status_code == 200
    assert amend_res.json()["total_amendments"] > 0
