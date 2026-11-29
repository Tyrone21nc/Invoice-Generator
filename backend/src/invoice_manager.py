import csv
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, Any


def get_next_invoice_number(history_path: str = "data/invoice_history.csv") -> str:
    """
    Generate the next sequential invoice ID in the format INV-YYYY-XXX.
    Starts at INV-<CurrentYear>-001 if no history file exists yet.
    """
    current_year = date.today().year
    prefix = f"INV-{current_year}-"
    path = Path(history_path)

    if not path.exists():
        return f"{prefix}001"

    max_seq = 0
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            inv_id = row.get("invoice_number", "").strip()
            if inv_id.startswith(prefix):
                try:
                    seq = int(inv_id.split("-")[-1])
                    if seq > max_seq:
                        max_seq = seq
                except ValueError:
                    continue

    return f"{prefix}{max_seq + 1:03d}"


def calculate_dates(payment_terms: str, issue_date: date | None = None) -> Dict[str, str]:
    """
    Parse payment terms like 'Net 15' or 'Net 30' and return ISO formatted
    issue_date and due_date strings.
    """
    start_date = issue_date or date.today() # for yesterday, just add >> date.today() - timedelta(days=1) << after the or
    days_to_add = 30  # Default fallback

    terms_clean = payment_terms.strip().lower()
    if terms_clean.startswith("net"):
        parts = terms_clean.split()
        if len(parts) == 2 and parts[1].isdigit():
            days_to_add = int(parts[1])
    elif "receipt" in terms_clean:
        days_to_add = 0

    due_date = start_date + timedelta(days=days_to_add)
    return {
        "issue_date": start_date.strftime("%m-%d-%Y"),
        "due_date": due_date.strftime("%m-%d-%Y"),
    }


def log_invoice(
    invoice_number: str,
    client_id: str,
    company_name: str,
    billing_month: str,
    total_amount: float,
    output_file: str,
    history_path: str = "data/invoice_history.csv",
) -> None:
    """Append a completed invoice record to invoice_history.csv."""
    path = Path(history_path)
    file_exists = path.exists()

    with path.open("a", encoding="utf-8", newline="") as f:
        fieldnames = [
            "invoice_number",
            "issue_date",
            "client_id",
            "company_name",
            "billing_month",
            "total_amount",
            "output_file",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "invoice_number": invoice_number,
            "issue_date": date.today().isoformat(),
            "client_id": client_id,
            "company_name": company_name,
            "billing_month": billing_month,
            "total_amount": f"{total_amount:.2f}",
            "output_file": output_file,
        })
