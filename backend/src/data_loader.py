import csv
import json
from pathlib import Path
from typing import Dict, List, Any


def load_client(client_id: str, clients_path: str = "data/clients.json") -> Dict[str, Any]:
    """Load and validate client billing metadata from clients.json."""
    path = Path(clients_path)
    if not path.exists():
        raise FileNotFoundError(f"Clients file not found at: {clients_path}")

    with path.open("r", encoding="utf-8") as f:
        clients = json.load(f)

    if client_id not in clients:
        valid_ids = ", ".join(clients.keys())
        raise ValueError(f"Client ID '{client_id}' not found. Available clients: {valid_ids}")

    client_data = clients[client_id]
    client_data["client_id"] = client_id
    return client_data


def load_timesheet_entries(client_id: str, billing_month: str, timesheet_path: str = "data/timesheet.csv") -> List[Dict[str, Any]]:
    """
    Read timesheet.csv and return rows matching client_id and billing_month (YYYY-MM).
    Converts hours to float and sorts entries chronologically.
    """
    path = Path(timesheet_path)
    if not path.exists():
        raise FileNotFoundError(f"Timesheet file not found at: {timesheet_path}")

    filtered_entries = []

    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            row_client = row.get("client_id", "").strip()
            row_date = row.get("date", "").strip()

            if row_client == client_id and row_date.startswith(billing_month):
                try:
                    hours = float(row["hours"])
                except (ValueError, KeyError) as e:
                    raise ValueError(f"Invalid hours value on row {row_num} of {timesheet_path}") from e

                if hours <= 0:
                    continue  # Skip zero or negative hour entries

                filtered_entries.append({
                    "date": row_date,
                    "task_description": row.get("task_description", "").strip(),
                    "hours": hours
                })

    if not filtered_entries:
        raise ValueError(f"No billable entries found for client '{client_id}' in '{billing_month}'.")

    # Sort entries by date ascending
    filtered_entries.sort(key=lambda x: x["date"])
    return filtered_entries
