import argparse
import sys
from src.data_loader import load_client, load_timesheet_entries
from src.invoice_manager import get_next_invoice_number, calculate_dates, log_invoice
from src.template_engine import generate_invoice_excel


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Automated Invoice & Timesheet Generator (Excel .xlsx)"
    )
    parser.add_argument(
        "--client",
        required=True,
        help="Client ID from data/clients.json (e.g., CL-001)",
    )
    parser.add_argument(
        "--month",
        required=True,
        help="Billing period in YYYY-MM format (e.g., 2026-11)",
    )
    parser.add_argument(
        "--timesheet",
        default="data/timesheet.csv",
        help="Path to input timesheet CSV (default: data/timesheet.csv)",
    )
    parser.add_argument(
        "--clients-file",
        default="data/clients.json",
        help="Path to client metadata JSON (default: data/clients.json)",
    )

    args = parser.parse_args()

    try:
        # 1. Load & validate client + timesheet data
        client_data = load_client(args.client, clients_path=args.clients_file)
        entries = load_timesheet_entries(
            args.client, args.month, timesheet_path=args.timesheet
        )

        # 2. Generate sequential invoice ID & due dates
        invoice_number = get_next_invoice_number()
        dates = calculate_dates(client_data["payment_terms"])
        invoice_meta = {"invoice_number": invoice_number, **dates}

        # 3. Build styled Excel invoice
        result = generate_invoice_excel(client_data, entries, invoice_meta)

        # 4. Log invoice to audit trail
        log_invoice(
            invoice_number=invoice_number,
            client_id=args.client,
            company_name=client_data["company_name"],
            billing_month=args.month,
            total_amount=result["grand_total"],
            output_file=result["output_path"],
        )

        print(f"Success! Generated {result['output_path']}")
        print(f"Invoice #: {invoice_number} | Total Due: ${result['grand_total']:,.2f} | Due: {dates['due_date']}")

    except (FileNotFoundError, ValueError) as err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
