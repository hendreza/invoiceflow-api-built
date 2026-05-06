from openpyxl import Workbook

from app.utilities.excel_parser import parse_invoice_excel


def test_valid_excel_file_is_parsed(tmp_path):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "invoice info"
    worksheet.append([
        "invoice_number",
        "invoice_date",
        "name",
        "last_name",
        "phone",
        "email",
        "location",
        "description",
        "unit_price",
        "quantity",
        "total",
    ])
    worksheet.append(["INV-001", "2026-01-01", "Jane", "Doe", "0711234567", "jane@example.com", "Centurion", "Service", 100, 2, 200])

    file_path = tmp_path / "invoice.xlsx"
    workbook.save(file_path)

    result = parse_invoice_excel(file_path)

    assert result.total_rows == 1
    assert len(result.rows) == 1
    assert not result.errors
    assert result.rows[0].invoice_number == "INV-001"


def test_invalid_total_creates_row_error(tmp_path):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "invoice info"
    worksheet.append([
        "invoice_number",
        "invoice_date",
        "name",
        "last_name",
        "phone",
        "email",
        "location",
        "description",
        "unit_price",
        "quantity",
        "total",
    ])
    worksheet.append(["INV-001", "2026-01-01", "Jane", "Doe", "0711234567", "jane@example.com", "Centurion", "Service", 100, 2, 250])

    file_path = tmp_path / "invoice.xlsx"
    workbook.save(file_path)

    result = parse_invoice_excel(file_path)

    assert result.total_rows == 1
    assert not result.rows
    assert len(result.errors) == 1
    assert "total does not match" in result.errors[0].error_message
