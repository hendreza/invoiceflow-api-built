from decimal import Decimal
from pathlib import Path

from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.exceptions import ConflictException, NotFoundException, ValidationException
from app.features.audit_logs.audit_log_crud import create_audit_log
from app.features.customers.customer_crud import get_customer_by_id
from app.features.generated_files.generated_file_model import GeneratedFileModel
from app.features.invoice_items.invoice_item_model import InvoiceItemModel
from app.features.invoice_items.invoice_item_schema import InvoiceItemCreate
from app.features.invoices.invoice_model import InvoiceModel
from app.features.invoices.invoice_schema import InvoiceCreate, InvoiceUpdate
from app.utilities.pdf_generator import generate_invoice_pdf


def get_invoice_by_id(db: Session, invoice_id: str) -> InvoiceModel | None:
    return (
        db.query(InvoiceModel)
        .options(joinedload(InvoiceModel.customer), joinedload(InvoiceModel.items))
        .filter(InvoiceModel.id == invoice_id)
        .first()
    )


def get_invoice_by_number(db: Session, invoice_number: str) -> InvoiceModel | None:
    return db.query(InvoiceModel).filter(InvoiceModel.invoice_number == invoice_number).first()


def list_invoices(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[InvoiceModel], int]:
    query = db.query(InvoiceModel).options(joinedload(InvoiceModel.items)).order_by(InvoiceModel.created_at.desc())
    return query.offset(skip).limit(limit).all(), query.count()


def calculate_item_amounts(item: InvoiceItemCreate) -> dict[str, Decimal]:
    subtotal = item.quantity * item.unit_price
    discount = item.discount or Decimal("0.00")
    taxable_amount = subtotal - discount
    if taxable_amount < 0:
        raise ValidationException("Item discount cannot be greater than item subtotal.")

    tax_amount = taxable_amount * (item.tax_rate or Decimal("0.00")) / Decimal("100")
    line_total = taxable_amount + tax_amount

    return {
        "subtotal": subtotal.quantize(Decimal("0.01")),
        "discount": discount.quantize(Decimal("0.01")),
        "tax_amount": tax_amount.quantize(Decimal("0.01")),
        "line_total": line_total.quantize(Decimal("0.01")),
    }


def calculate_invoice_totals(items: list[InvoiceItemCreate]) -> dict[str, Decimal]:
    subtotal = Decimal("0.00")
    discount_total = Decimal("0.00")
    tax_total = Decimal("0.00")
    grand_total = Decimal("0.00")

    for item in items:
        amounts = calculate_item_amounts(item)
        subtotal += amounts["subtotal"]
        discount_total += amounts["discount"]
        tax_total += amounts["tax_amount"]
        grand_total += amounts["line_total"]

    return {
        "subtotal": subtotal.quantize(Decimal("0.01")),
        "discount_total": discount_total.quantize(Decimal("0.01")),
        "tax_total": tax_total.quantize(Decimal("0.01")),
        "grand_total": grand_total.quantize(Decimal("0.01")),
    }


def create_invoice(db: Session, payload: InvoiceCreate, user_id: str | None = None) -> InvoiceModel:
    if get_invoice_by_number(db, payload.invoice_number):
        raise ConflictException("An invoice with this invoice number already exists.")

    if get_customer_by_id(db, payload.customer_id) is None:
        raise NotFoundException("Customer not found.")

    totals = calculate_invoice_totals(payload.items)
    invoice = InvoiceModel(
        invoice_number=payload.invoice_number,
        customer_id=payload.customer_id,
        invoice_date=payload.invoice_date,
        due_date=payload.due_date,
        subtotal=totals["subtotal"],
        discount_total=totals["discount_total"],
        tax_total=totals["tax_total"],
        grand_total=totals["grand_total"],
        status="draft",
        notes=payload.notes,
    )
    db.add(invoice)
    db.flush()

    for item in payload.items:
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

    create_audit_log(db, "invoice_created", "invoice", invoice.id, user_id, f"Invoice {invoice.invoice_number} created.")
    db.commit()
    return get_invoice_by_id(db, invoice.id)


def update_invoice(db: Session, invoice_id: str, payload: InvoiceUpdate, user_id: str | None = None) -> InvoiceModel:
    invoice = get_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise NotFoundException("Invoice not found.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(invoice, field, value)

    create_audit_log(db, "invoice_updated", "invoice", invoice.id, user_id, f"Invoice {invoice.invoice_number} updated.")
    db.commit()
    return get_invoice_by_id(db, invoice.id)


def delete_invoice(db: Session, invoice_id: str, user_id: str | None = None) -> None:
    invoice = get_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise NotFoundException("Invoice not found.")

    create_audit_log(db, "invoice_deleted", "invoice", invoice.id, user_id, f"Invoice {invoice.invoice_number} deleted.")
    db.delete(invoice)
    db.commit()


def generate_pdf_for_invoice(db: Session, invoice_id: str, user_id: str | None = None) -> GeneratedFileModel:
    settings = get_settings()
    invoice = get_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise NotFoundException("Invoice not found.")

    file_path = generate_invoice_pdf(invoice, settings.generated_pdf_dir)
    generated_file = GeneratedFileModel(
        invoice_id=invoice.id,
        file_name=Path(file_path).name,
        file_path=str(file_path),
        file_type="pdf",
    )
    invoice.status = "pdf_generated"
    db.add(generated_file)
    create_audit_log(db, "pdf_generated", "invoice", invoice.id, user_id, f"PDF generated for invoice {invoice.invoice_number}.")
    db.commit()
    db.refresh(generated_file)
    return generated_file


def get_latest_invoice_pdf_path(db: Session, invoice_id: str) -> Path:
    invoice = get_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise NotFoundException("Invoice not found.")

    generated_file = (
        db.query(GeneratedFileModel)
        .filter(GeneratedFileModel.invoice_id == invoice_id, GeneratedFileModel.file_type == "pdf")
        .order_by(GeneratedFileModel.created_at.desc())
        .first()
    )
    if generated_file is None:
        raise NotFoundException("No PDF has been generated for this invoice yet.")

    file_path = Path(generated_file.file_path)
    if not file_path.exists():
        raise NotFoundException("PDF file is missing from storage.")

    return file_path
