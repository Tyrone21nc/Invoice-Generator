# Automated Invoice & Timesheet Generator

A Python CLI tool that transforms raw CSV timesheet logs and JSON client configurations into print-ready, dynamically styled Excel (`.xlsx`) invoices using `openpyxl`.

![Sample Generated Invoice](assets/sample_invoice.png)

## Key Features
* **Smart Filtering & Validation:** Extracts billable hours by client ID and billing period (`YYYY-MM`) with defensive error handling.
* **Dynamic Template Engine:** Clones a base `.xlsx` template, inserts rows dynamically for any number of work sessions, and preserves cell borders, fonts, and currency formatting.
* **Native Excel Formulas:** Injects live `=C14*D14` and `=SUM(...)` formulas rather than hardcoded totals.
* **Audit Trail & Sequential IDs:** Auto-increments invoice numbers (`INV-YYYY-XXX`), calculates due dates from payment terms (`Net 15`/`Net 30`), and logs generated invoices to CSV.

## Quick Start
```bash
git clone https://github.com
cd invoice-generator
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Generate an invoice
python -m src.cli --client CL-001 --month 2026-11
```

## Project Structure
```text
├── data/               # Input timesheets, client configs, and invoice audit log
├── templates/          # Base Excel invoice template
├── src/
│   ├── data_loader.py      # CSV/JSON parsing and validation
│   ├── invoice_manager.py  # Sequential IDs, date math, and audit logging
│   ├── template_engine.py  # openpyxl styling, row insertion, and formula injection
│   └── cli.py              # Command-line interface
└── setup_template.py   # Reproducible script to build the base .xlsx template
```
