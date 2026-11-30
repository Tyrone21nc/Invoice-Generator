import csv
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from src.data_loader import load_client, load_timesheet_entries
from src.invoice_manager import get_next_invoice_number, calculate_dates, log_invoice
from src.template_engine import generate_invoice_excel

app = FastAPI(title="Invoice Generator API")

# Allow the Vanilla JS frontend to talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    client_id: str
    billing_month: str  # e.g., "2026-11"

@app.get("/")
def baseFile():
    return FileResponse(path="../frontend/index.html", media_type="text/html")

@app.get("/clients")
def list_clients():
    """Return all clients from data/clients.json for the UI dropdown."""
    path = Path("data/clients.json")
    if not path.exists():
        raise HTTPException(status_code=404, detail="clients.json not found")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/history")
def get_history():
    """Return logged invoices from data/invoice_history.csv."""
    path = Path("data/invoice_history.csv")
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@app.post("/generate")
def create_invoice(req: GenerateRequest):
    """Run the exact same pipeline as cli.py and return the result."""
    try:
        client_data = load_client(req.client_id)
        entries = load_timesheet_entries(req.client_id, req.billing_month)

        invoice_number = get_next_invoice_number()
        dates = calculate_dates(client_data["payment_terms"])
        invoice_meta = {"invoice_number": invoice_number, **dates}

        result = generate_invoice_excel(client_data, entries, invoice_meta)

        log_invoice(
            invoice_number=invoice_number,
            client_id=req.client_id,
            company_name=client_data["company_name"],
            billing_month=req.billing_month,
            total_amount=result["grand_total"],
            output_file=result["output_path"],
        )

        filename = Path(result["output_path"]).name
        return {
            "invoice_number": invoice_number,
            "company_name": client_data["company_name"],
            "billing_month": req.billing_month,
            "grand_total": result["grand_total"],
            "due_date": dates["due_date"],
            "output_path": result["output_path"],
            "filename": filename,
        }

    except (FileNotFoundError, ValueError) as err:
        raise HTTPException(status_code=400, detail=str(err))


@app.get("/download/{filename}")
def download_invoice(filename: str):
    """Download a generated .xlsx invoice from the invoices/ folder."""
    file_path = Path("invoices") / Path(filename).name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Invoice file not found")
    return FileResponse(
        path=file_path,
        filename=file_path.name,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

@app.get("/timesheet")
def list_timesheets():
    """Return all timesheet files from the ./data/timesheet.csv folder."""
    path = Path("./data/timesheet.csv")
    if not path.exists():
        raise HTTPException(status_code=404, detail="timesheets file not found")
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.reader(f))