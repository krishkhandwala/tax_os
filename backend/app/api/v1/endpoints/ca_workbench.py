"""
TaxOS CA Firm Workbench REST API Endpoints
Handles multi-client management, real Excel/CSV/GSTR-2B JSON file uploads,
3-in-1 reconciliation + MSME/TDS audits, and 5-sheet Excel Working Paper downloads.
"""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import Optional

from backend.app.services.reconciliation.excel_parser import (
    parse_purchase_register_file,
    parse_gstr2b_file
)
from backend.app.services.reconciliation.ca_workbench import (
    load_ca_clients,
    add_ca_client,
    run_ca_purchase_audit,
    generate_working_paper_xlsx,
    generate_sample_purchase_xlsx,
    generate_sample_gstr2b_json,
    WORKBENCH_CACHE
)

router = APIRouter()


class CreateClientDTO(BaseModel):
    name: str = Field(..., min_length=2)
    gstin: str = Field(..., min_length=15, max_length=15)
    pan: str = Field(..., min_length=10, max_length=10)
    entity_type: str = Field(default="Private Limited")
    tax_rate: float = Field(default=0.25168)


@router.get("/clients")
def list_clients():
    """Returns all CA firm clients."""
    clients = load_ca_clients()
    return {"count": len(clients), "clients": clients}


@router.post("/clients")
def create_client(dto: CreateClientDTO):
    """Adds a new client to the CA firm's workspace."""
    client = add_ca_client(
        name=dto.name,
        gstin=dto.gstin,
        pan=dto.pan,
        entity_type=dto.entity_type,
        tax_rate=dto.tax_rate
    )
    return {"status": "CREATED", "client": client}


@router.get("/audit/{client_id}")
def get_or_run_default_audit(client_id: str, tolerance: float = 10.0):
    """Returns cached audit for client or runs a sample demonstration audit."""
    if client_id in WORKBENCH_CACHE:
        return WORKBENCH_CACHE[client_id]
    return run_ca_purchase_audit(client_id=client_id, tolerance=tolerance)


@router.post("/reconcile-files")
async def reconcile_uploaded_files(
    client_id: str = Form("CLI-APEX-001"),
    tolerance: float = Form(10.0),
    as_of_date: str = Form("2024-11-20"),
    purchase_file: Optional[UploadFile] = File(None),
    gstr2b_file: Optional[UploadFile] = File(None)
):
    """
    Accepts real client Purchase Register (.xlsx / .csv) and GSTR-2B (.json / .xlsx / .csv),
    runs fuzzy invoice matching + MSME 43B(h) + TDS 40(a)(ia) audit, and returns full exception report.
    """
    books_records = None
    twob_records = None
    upload_meta = {"purchase_file": None, "gstr2b_file": None}

    try:
        if purchase_file and purchase_file.filename:
            p_bytes = await purchase_file.read()
            parsed_p = parse_purchase_register_file(p_bytes, purchase_file.filename)
            books_records = parsed_p["records"]
            upload_meta["purchase_file"] = {
                "filename": parsed_p["filename"],
                "detected_header_row": parsed_p["detected_header_row"],
                "mapped_columns": parsed_p["mapped_columns"],
                "record_count": parsed_p["record_count"]
            }

        if gstr2b_file and gstr2b_file.filename:
            t_bytes = await gstr2b_file.read()
            parsed_t = parse_gstr2b_file(t_bytes, gstr2b_file.filename)
            twob_records = parsed_t["records"]
            upload_meta["gstr2b_file"] = {
                "filename": parsed_t["filename"],
                "format": parsed_t.get("format", "TABULAR"),
                "record_count": parsed_t["record_count"]
            }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"File parsing failed: {e}")

    audit = run_ca_purchase_audit(
        client_id=client_id,
        books_invoices=books_records,
        twob_invoices=twob_records,
        tolerance=tolerance,
        as_of_date=as_of_date
    )
    audit["upload_metadata"] = upload_meta
    WORKBENCH_CACHE[client_id] = audit
    return audit


@router.get("/export-working-paper/{client_id}")
def export_working_paper(client_id: str):
    """Exports a Partner-ready 5-sheet styled Excel (.xlsx) Working Paper for the selected client."""
    audit = WORKBENCH_CACHE.get(client_id) or run_ca_purchase_audit(client_id=client_id)
    xlsx_bytes = generate_working_paper_xlsx(audit)
    safe_name = audit["client"]["name"].replace(" ", "_")
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="TaxOS_Working_Paper_{safe_name}.xlsx"'}
    )


@router.get("/sample-files/purchase-register.xlsx")
def download_sample_purchase_excel():
    """Downloads a realistic Tally-exported Purchase Register .xlsx for testing."""
    data = generate_sample_purchase_xlsx()
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="Sample_Tally_Purchase_Register.xlsx"'}
    )


@router.get("/sample-files/gstr2b.json")
def download_sample_gstr2b_json():
    """Downloads a realistic Official GST Portal GSTR-2B .json file for testing."""
    data = generate_sample_gstr2b_json()
    return Response(
        content=data,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="Sample_Official_GSTR2B.json"'}
    )
