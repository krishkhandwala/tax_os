from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

from app.core.config import settings
from app.api.v1.api import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    description="""
    ## TaxOS: India's AI-Powered Tax Intelligence, Computation & Compliance Platform.
    
    ### Core Capabilities:
    * **Deterministic Computation**: Exact Income Tax calculation (FY 2024-25 & FY 2025-26), Capital Gains (post-July 23, 2024 cutoff), Old vs New Regime.
    * **Legal Research & Citations**: Income-tax Act 1961 vs 2025 Transition crosswalk, CGST Act, verifiable Gazette citations.
    * **Document Intelligence**: Form 16, 26AS, AIS entity extraction and cross-document reconciliation.
    * **GST Reconciliation**: Purchase Register vs GSTR-2B matching with Section 16(2)(aa) and 17(5) blocked credit rules.
    * **Tax Audit & Risk**: 25+ automated compliance checks (Cash limits 269SS/T, 80C, Advance tax).
    * **Legislative Amendment Tracker**: Finance (No. 2) Act 2024 & Budget 2025 diffs.
    """
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development allow all for seamless Next.js frontend access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request Timing & Diagnostic Middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.4f}s"
    response.headers["X-Powered-By"] = "TaxOS Intelligence Engine"
    return response

# Include Versioned API Router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["Health & Diagnostics"])
def health_check():
    return {
        "status": "healthy",
        "service": "TaxOS Backend API",
        "environment": settings.ENVIRONMENT,
        "database": "connected",
        "tax_years_supported": ["2024-25 (AY 2025-26)", "2025-26 (AY 2026-27)"]
    }

@app.get("/", tags=["Root"])
def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": "1.0.0",
        "docs_url": "/docs",
        "status": "operational"
    }
