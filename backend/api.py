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

# Allow React dev server (Vite default port 5173) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class InvoiceRequest(BaseModel):
    client_id: str
    billing_month: str

@app.get("/api/clients")
def get_clients():
    with open("data/clients.json", "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api/preview")
def preview_timesheet(client_id: str, month: str):
    try:
        client = load_client(client_id)
        entries = load_timesheet_entries(client_id, month)
        return {"client": client, "entries": entries}
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/generate")
def generate_invoice(payload: InvoiceRequest):
    try:
        client_data = load_client(payload.client_id)
        entries = load_timesheet_entries(payload.client_id, payload.billing_month)
        invoice_number = get_next_invoice_number()
        dates = calculate_dates(client_data["payment_terms"])
        meta = {"invoice_number": invoice_number, **dates}

        result = generate_invoice_excel(client_data, entries, meta)
        log_invoice(
            invoice_number=invoice_number,
            client_id=payload.client_id,
            company_name=client_data["company_name"],
            billing_month=payload.billing_month,
            total_amount=result["grand_total"],
            output_file=result["output_path"],
        )

        # Stream the .xlsx binary file directly to React for download
        filename = Path(result["output_path"]).name
        return FileResponse(
            path=result["output_path"],
            filename=filename,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
