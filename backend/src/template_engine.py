from copy import copy
from pathlib import Path
from typing import Dict, List, Any
from openpyxl import load_workbook
from datetime import datetime


def _copy_row_style(ws, source_row: int, target_row: int, max_col: int = 5) -> None:
    """Copy font, fill, border, alignment, and number_format from source_row to target_row."""
    for col_idx in range(1, max_col + 1):
        src_cell = ws.cell(row=source_row, column=col_idx)
        dst_cell = ws.cell(row=target_row, column=col_idx)

        if src_cell.has_style:
            dst_cell.font = copy(src_cell.font)
            dst_cell.fill = copy(src_cell.fill)
            dst_cell.border = copy(src_cell.border)
            dst_cell.alignment = copy(src_cell.alignment)
            dst_cell.number_format = src_cell.number_format


def generate_invoice_excel(
    client_data: Dict[str, Any],
    entries: List[Dict[str, Any]],
    invoice_meta: Dict[str, str],
    template_path: str = "templates/invoice_template.xlsx",
    output_dir: str = "invoices",
) -> Dict[str, Any]:
    """
    Populate the Excel invoice template with client details, line items, and dynamic formulas.
    Returns the output file path and calculated grand total for audit logging.
    """
    tpl_path = Path(template_path)
    if not tpl_path.exists():
        raise FileNotFoundError(f"Template not found at: {template_path}")

    wb = load_workbook(tpl_path)
    ws = wb.active

    # 1. Populate Invoice Metadata (Top Right)
    ws["E2"] = invoice_meta["invoice_number"]
    ws["E3"] = invoice_meta["issue_date"]
    ws["E4"] = invoice_meta["due_date"]
    ws["E5"] = client_data["payment_terms"]

    # 2. Populate Bill To Details (Left Side)
    ws["A8"] = client_data["company_name"]
    ws["A9"] = f"Attn: {client_data['contact_name']}"
    ws["A10"] = client_data["address"]
    ws["A11"] = client_data["email"]

    # 3. Insert Extra Rows if More Than 1 Line Item Exists
    start_row = 14
    num_entries = len(entries)
    if num_entries > 1:
        ws.insert_rows(idx=start_row + 1, amount=num_entries - 1)
        for offset in range(1, num_entries):
            _copy_row_style(ws, source_row=start_row, target_row=start_row + offset)

    # 4. Write Line Items & Dynamic Row Formulas
    hourly_rate = float(client_data["hourly_rate"])
    subtotal_numeric = 0.0

    for idx, entry in enumerate(entries):
        current_row = start_row + idx
        hours = float(entry["hours"])
        subtotal_numeric += hours * hourly_rate

        # Convert YYYY-MM-DD to MM-DD-YYYY
        formatted_date = datetime.strptime(entry["date"], "%Y-%m-%d").strftime("%m-%d-%Y")

        ws.cell(row=current_row, column=1, value=entry["date"])
        ws.cell(row=current_row, column=2, value=entry["task_description"])
        ws.cell(row=current_row, column=3, value=hours)
        ws.cell(row=current_row, column=4, value=hourly_rate)
        # Live Excel formula for line total (Hours * Rate)
        ws.cell(row=current_row, column=5, value=f"=C{current_row}*D{current_row}")

    # 5. Update Dynamic Totals Block Below Line Items
    end_row = start_row + num_entries - 1
    totals_start_row = end_row + 2  # Leaves 1 blank spacer row after line items
    tax_rate = float(client_data.get("tax_rate", 0.0))

    # Subtotal row
    ws.cell(row=totals_start_row, column=5, value=f"=SUM(E{start_row}:E{end_row})")

    # Tax row
    tax_row = totals_start_row + 1
    ws.cell(row=tax_row, column=4, value=f"Tax ({tax_rate * 100:.0f}%):")
    ws.cell(row=tax_row, column=5, value=f"=E{totals_start_row}*{tax_rate}")

    # Total Due row
    grand_total_row = totals_start_row + 2
    ws.cell(row=grand_total_row, column=5, value=f"=E{totals_start_row}+E{tax_row}")

    grand_total_numeric = subtotal_numeric * (1 + tax_rate)

    # 6. Save Output Workbook
    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)

    safe_company = "".join(c if c.isalnum() else "_" for c in client_data["company_name"]).strip("_")
    filename = f"{invoice_meta['invoice_number']}_{safe_company}.xlsx"
    output_path = out_folder / filename

    wb.save(output_path)

    return {
        "output_path": str(output_path),
        "grand_total": round(grand_total_numeric, 2),
    }
