import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def create_invoice_template():
    os.makedirs("templates", exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Invoice"

    # Hide gridlines for a clean, PDF-like appearance
    ws.views.sheetView[0].showGridLines = False

    # Styling definitions
    navy_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    zebra_fill = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
    title_font = Font(name="Calibri", size=22, bold=True, color="1F4E78")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=11, bold=True)
    regular_font = Font(name="Calibri", size=11)
    thin_border = Border(
        bottom=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9")
    )

    # 1. Header & Sender Info
    ws["A1"] = "INVOICE"
    ws["A1"].font = title_font
    ws["A2"] = "Your Consulting LLC"
    ws["A2"].font = bold_font
    ws["A3"] = "123 Developer Way, Suite 100"
    ws["A4"] = "billing@yourconsulting.com"

    # 2. Invoice Metadata Placeholders (Right Side)
    meta_labels = [("D2", "Invoice #:"), ("D3", "Issue Date:"), ("D4", "Due Date:"), ("D5", "Terms:")]
    for cell, text in meta_labels:
        ws[cell] = text
        ws[cell].font = bold_font
        ws[cell].alignment = Alignment(horizontal="right")

    # 3. Bill To Section
    ws["A7"] = "BILL TO:"
    ws["A7"].font = bold_font
    # Rows 8-11 are reserved for Client Name, Contact, Address, and Email

    # 4. Line-Item Table Header (Row 13)
    headers = ["Date", "Task Description", "Hours", "Rate", "Total"]
    for col_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=13, column=col_idx, value=text)
        cell.font = header_font
        cell.fill = navy_fill
        cell.alignment = Alignment(horizontal="center" if col_idx != 2 else "left")

    # 5. Sample Placeholder Row (Row 14) - Your script will clone this style
    ws.cell(row=14, column=1).alignment = Alignment(horizontal="center")
    ws.cell(row=14, column=2).alignment = Alignment(horizontal="left")
    ws.cell(row=14, column=3).number_format = "0.00"
    ws.cell(row=14, column=4).number_format = "$#,##0.00"
    ws.cell(row=14, column=5).number_format = "$#,##0.00"
    for col_idx in range(1, 6):
        ws.cell(row=14, column=col_idx).border = thin_border
        ws.cell(row=14, column=col_idx).font = regular_font

    # 6. Totals Block (Rows 16-18 - will shift down dynamically when rows are inserted)
    totals_labels = [(16, "Subtotal:"), (17, "Tax:"), (18, "TOTAL DUE:")]
    for row_idx, label in totals_labels:
        lbl_cell = ws.cell(row=row_idx, column=4, value=label)
        val_cell = ws.cell(row=row_idx, column=5)
        lbl_cell.font = bold_font
        lbl_cell.alignment = Alignment(horizontal="right")
        val_cell.number_format = "$#,##0.00"
        if row_idx == 18:
            val_cell.font = bold_font
            val_cell.fill = zebra_fill

    # 7. Column Widths & Print Settings (Fits on 1 page wide)
    col_widths = {"A": 14, "B": 48, "C": 10, "D": 14, "E": 16}
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    output_path = "templates/invoice_template.xlsx"
    wb.save(output_path)
    print(f"Template successfully created at {output_path}")

if __name__ == "__main__":
    create_invoice_template()
