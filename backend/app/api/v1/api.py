from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    tax,
    research,
    documents,
    gst,
    compliance,
    amendments,
    reports,
    ai_lab,
    transactions,
    digital_twin,
    simulations,
    demo,
    finance,
    training_pipeline,
    graph_rag,
    ca_workbench
)

api_router = APIRouter()
api_router.include_router(ca_workbench.router, prefix="/ca", tags=["CA Firm Monthly Compliance Workbench"])
api_router.include_router(graph_rag.router, prefix="/graph-rag", tags=["Temporal GraphRAG & Self-RAG Engine"])
api_router.include_router(training_pipeline.router, prefix="/model-pipeline", tags=["TaxOS AI Model & Statutory Engine Pipeline"])
api_router.include_router(finance.router, prefix="/finance", tags=["Finance Command & Multi-Reconciliation Engine"])
api_router.include_router(demo.router, prefix="/demo", tags=["Interactive Demo & Scenario Testing Data"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication & Tenancy"])
api_router.include_router(tax.router, prefix="/tax", tags=["Deterministic Tax Computation"])
api_router.include_router(transactions.router, prefix="/transactions", tags=["Transaction Intelligence & Classification"])
api_router.include_router(digital_twin.router, prefix="/digital-twin", tags=["Adaptive Tax Digital Twin"])
api_router.include_router(simulations.router, prefix="/simulations", tags=["Counterfactual Scenario Simulation"])
api_router.include_router(research.router, prefix="/research", tags=["AI Tax Analyst & Legal Research"])
api_router.include_router(ai_lab.router, prefix="/ai", tags=["AI Research Lab & Model Trainer"])
api_router.include_router(documents.router, prefix="/documents", tags=["Tax Document Intelligence"])
api_router.include_router(gst.router, prefix="/gst", tags=["GST Intelligence & Reconciliation"])
api_router.include_router(compliance.router, prefix="/compliance", tags=["Compliance Calendar & Audit Engine"])
api_router.include_router(amendments.router, prefix="/amendments", tags=["Legislative Amendment Tracker"])
api_router.include_router(reports.router, prefix="/reports", tags=["Statutory Reports & Statements"])
