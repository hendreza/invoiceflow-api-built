import json
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

from fastapi import UploadFile
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.exceptions import NotFoundException, ValidationException
from app.features.audit_logs.audit_log_crud import create_audit_log
from app.features.customers.customer_model import CustomerModel
from app.features.import_batches.import_batch_model import ImportBatchErrorModel, ImportBatchModel
from app.features.invoice_items.invoice_item_model import InvoiceItemModel
from app.features.invoice_items.invoice_item_schema import InvoiceItemCreate
from app.features.invoices.invoice_crud import calculate_invoice_totals, calculate_item_amounts, get_invoice_by_number
from app.features.invoices.invoice_model import InvoiceModel
from app.utilities.excel_parser import InvoiceExcelRow, parse_invoice_excel
from app.utilities.file_storage import save_upload_file


def get_import_batch_by_id(db: Session, batch_id: str) -> ImportBatchModel | None:
    return (
        db.query(ImportBatchModel)
        .options(joinedload(ImportBatchModel.errors))
        .filter(ImportBatchModel.id == batch_id)
        .first()
    )


def list_import_batches(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[ImportBatchModel], int]:
    query = db.query(ImportBatchModel).order_by(ImportBatchModel.created_at.desc())
    return query.offset(skip).limit(limit).all(), query.count()


def list_import_batch_errors(db: Session, batch_id: str) -> list[ImportBatchErrorModel]:
    batch = get_import_batch_by_id(db, batch_id)
    if batch is None:
        raise NotFoundException("Import batch not found.")
    return batch.errors


def _get_or_create_customer_from_excel_row(db: Session, row: InvoiceExcelRow) -> CustomerModel:
    customer = db.query(CustomerModel).filter(CustomerModel.email == row.email.lower()).first()
    if customer:
        return customer

    customer = CustomerModel(
        name=f"{row.name} {row.last_name}".strip(),
        email=row.email.lower(),
        phone=row.phone,
        billing_address=row.location,
    )
    db.add(customer)
    db.flush()
    return customer


def _add_import_error(db: Session, batch_id: str, row_number: int, error_message: str, raw_data: dict | None = None) -> None:
    db.add(
        ImportBatchErrorModel(
            import_batch_id=batch_id,
            row_number=row_number,
            error_message=error_message,
            raw_row_data=json.dumps(raw_data or {}, default=str),
        )
    )


def _build_item_create(row: InvoiceExcelRow) -> InvoiceItemCreate:
    return InvoiceItemCreate(
        description=row.description,
        quantity=row.quantity,
        unit_price=row.unit_price,
        tax_rate=Decimal("0.00"),
        discount=Decimal("0.00"),
    )


def import_invoices_from_excel(db: Session, upload_file: UploadFile, user_id: str | None = None) -> ImportBatchModel:
    settings = get_settings()
    saved_file_path = save_upload_file(upload_file, settings.upload_dir)

    try:
        parse_result = parse_invoice_excel(saved_file_path)
    except Exception as exc:
        batch = ImportBatchModel(
            file_name=upload_file.filename or saved_file_path.name,
            file_path=str(saved_file_path),
            total_rows=0,
            successful_rows=0,
            failed_rows=1,
            status="failed",
            created_by_id=user_id,
        )
        db.add(batch)
        db.flush()
        _add_import_error(db, batch.id, 0, str(exc), {})
        create_audit_log(db, "excel_import_failed", "import_batch", batch.id, user_id, str(exc))
        db.commit()
        return get_import_batch_by_id(db, batch.id)

    batch = ImportBatchModel(
        file_name=upload_file.filename or saved_file_path.name,
        file_path=str(saved_file_path),
        total_rows=parse_result.total_rows,
        successful_rows=0,
        failed_rows=0,
        status="processing",
        created_by_id=user_id,
    )
    db.add(batch)
    db.flush()

    failed_rows = 0
    for error in parse_result.errors:
        failed_rows += 1
        _add_import_error(db, batch.id, error.row_number, error.error_message, error.raw_data)

    rows_by_invoice_number: dict[str, list[InvoiceExcelRow]] = defaultdict(list)
    for row in parse_result.rows:
        rows_by_invoice_number[row.invoice_number].append(row)

    successful_rows = 0
    for invoice_number, rows in rows_by_invoice_number.items():
        if get_invoice_by_number(db, invoice_number):
            for row in rows:
                failed_rows += 1
                _add_import_error(db, batch.id, row.row_number, f"Invoice number {invoice_number} already exists.", row.__dict__)
            continue

        try:
            first_row = rows[0]
            customer = _get_or_create_customer_from_excel_row(db, first_row)
            items = [_build_item_create(row) for row in rows]
            totals = calculate_invoice_totals(items)
            invoice = InvoiceModel(
                invoice_number=invoice_number,
                customer_id=customer.id,
                invoice_date=first_row.invoice_date,
                due_date=first_row.invoice_date + timedelta(days=30),
                subtotal=totals["subtotal"],
                discount_total=totals["discount_total"],
                tax_total=totals["tax_total"],
                grand_total=totals["grand_total"],
                status="imported",
                notes=f"Imported from batch {batch.id}.",
            )
            db.add(invoice)
            db.flush()

            for item in items:
                amounts = calculate_item_amounts(item)
                db.add(
                    InvoiceItemModel(
                        invoice_id=invoice.id,
                        description=item.description,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                        tax_rate=item.tax_rate,
                        discount=item.discount,
                        line_total=amounts["line_total"],
                    )
                )
            successful_rows += len(rows)
        except Exception as exc:
            for row in rows:
                failed_rows += 1
                _add_import_error(db, batch.id, row.row_number, str(exc), row.__dict__)

    batch.successful_rows = successful_rows
    batch.failed_rows = failed_rows
    if failed_rows and successful_rows:
        batch.status = "completed_with_errors"
    elif failed_rows and not successful_rows:
        batch.status = "failed"
    else:
        batch.status = "completed"

    create_audit_log(
        db,
        "excel_import_completed",
        "import_batch",
        batch.id,
        user_id,
        f"Imported {successful_rows} rows with {failed_rows} failed rows.",
    )
    db.commit()
    return get_import_batch_by_id(db, batch.id)
