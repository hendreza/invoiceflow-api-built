from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openpyxl import load_workbook

from app.utilities.date_helpers import parse_excel_date

REQUIRED_COLUMNS = {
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
}


@dataclass
class InvoiceExcelRow:
    row_number: int
    invoice_number: str
    invoice_date: date
    name: str
    last_name: str
    phone: str
    email: str
    location: str
    description: str
    unit_price: Decimal
    quantity: Decimal
    total: Decimal


@dataclass
class ExcelRowError:
    row_number: int
    error_message: str
    raw_data: dict


@dataclass
class ExcelParseResult:
    total_rows: int
    rows: list[InvoiceExcelRow]
    errors: list[ExcelRowError]


def _to_decimal(value, field_name: str) -> Decimal:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, TypeError) as exc:
        raise ValueError(f"{field_name} must be a valid number.") from exc

    return decimal_value


def _clean_text(value, field_name: str) -> str:
    if value is None or str(value).strip() == "":
        raise ValueError(f"{field_name} is required.")
    return str(value).strip()


def parse_invoice_excel(file_path: str | Path, sheet_name: str = "invoice info") -> ExcelParseResult:
    workbook = load_workbook(file_path, data_only=True)
    if sheet_name not in workbook.sheetnames:
        raise ValueError(f"Sheet '{sheet_name}' was not found in the workbook.")

    worksheet = workbook[sheet_name]
    header_values = [cell.value for cell in worksheet[1]]
    headers = [str(value).strip() if value is not None else "" for value in header_values]
    missing_columns = REQUIRED_COLUMNS.difference(headers)
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")

    rows: list[InvoiceExcelRow] = []
    errors: list[ExcelRowError] = []

    for row_number, row_values in enumerate(worksheet.iter_rows(min_row=2, values_only=True), start=2):
        raw_data = dict(zip(headers, row_values, strict=False))
        if all(value is None for value in raw_data.values()):
            continue

        try:
            unit_price = _to_decimal(raw_data.get("unit_price"), "unit_price")
            quantity = _to_decimal(raw_data.get("quantity"), "quantity")
            total = _to_decimal(raw_data.get("total"), "total")

            if quantity <= 0:
                raise ValueError("quantity must be greater than zero.")
            if unit_price < 0:
                raise ValueError("unit_price cannot be negative.")

            expected_total = (unit_price * quantity).quantize(Decimal("0.01"))
            provided_total = total.quantize(Decimal("0.01"))
            if expected_total != provided_total:
                raise ValueError(f"total does not match unit_price * quantity. Expected {expected_total}.")

            rows.append(
                InvoiceExcelRow(
                    row_number=row_number,
                    invoice_number=_clean_text(raw_data.get("invoice_number"), "invoice_number"),
                    invoice_date=parse_excel_date(raw_data.get("invoice_date")),
                    name=_clean_text(raw_data.get("name"), "name"),
                    last_name=_clean_text(raw_data.get("last_name"), "last_name"),
                    phone=_clean_text(raw_data.get("phone"), "phone"),
                    email=_clean_text(raw_data.get("email"), "email").lower(),
                    location=_clean_text(raw_data.get("location"), "location"),
                    description=_clean_text(raw_data.get("description"), "description"),
                    unit_price=unit_price,
                    quantity=quantity,
                    total=total,
                )
            )
        except Exception as exc:
            errors.append(
                ExcelRowError(
                    row_number=row_number,
                    error_message=str(exc),
                    raw_data={key: str(value) if value is not None else None for key, value in raw_data.items()},
                )
            )

    return ExcelParseResult(total_rows=len(rows) + len(errors), rows=rows, errors=errors)
