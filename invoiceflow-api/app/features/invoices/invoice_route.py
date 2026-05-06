from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.features.generated_files.generated_file_schema import GeneratedFileRead
from app.features.invoices.invoice_crud import (
    create_invoice,
    delete_invoice,
    generate_pdf_for_invoice,
    get_invoice_by_id,
    get_latest_invoice_pdf_path,
    list_invoices,
    update_invoice,
)
from app.features.invoices.invoice_schema import InvoiceCreate, InvoiceRead, InvoiceUpdate
from app.features.users.user_model import UserModel
from app.utilities.response_builder import build_list_response, build_success_response

router = APIRouter(prefix="/invoices", tags=["Invoices"])


@router.post("")
def create_invoice_endpoint(
    payload: InvoiceCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    invoice = create_invoice(db, payload, current_user.id)
    return build_success_response("Invoice created successfully.", InvoiceRead.model_validate(invoice).model_dump(mode="json"))


@router.get("")
def list_invoices_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    invoices, total = list_invoices(db, skip, limit)
    data = [InvoiceRead.model_validate(invoice).model_dump(mode="json") for invoice in invoices]
    return build_list_response("Invoices loaded successfully.", data, total, skip, limit)


@router.get("/{invoice_id}")
def get_invoice_endpoint(
    invoice_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    from app.exceptions import NotFoundException

    invoice = get_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise NotFoundException("Invoice not found.")
    return build_success_response("Invoice loaded successfully.", InvoiceRead.model_validate(invoice).model_dump(mode="json"))


@router.put("/{invoice_id}")
def update_invoice_endpoint(
    invoice_id: str,
    payload: InvoiceUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    invoice = update_invoice(db, invoice_id, payload, current_user.id)
    return build_success_response("Invoice updated successfully.", InvoiceRead.model_validate(invoice).model_dump(mode="json"))


@router.delete("/{invoice_id}")
def delete_invoice_endpoint(
    invoice_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    delete_invoice(db, invoice_id, current_user.id)
    return build_success_response("Invoice deleted successfully.")


@router.post("/{invoice_id}/generate-pdf")
def generate_invoice_pdf_endpoint(
    invoice_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    generated_file = generate_pdf_for_invoice(db, invoice_id, current_user.id)
    return build_success_response("Invoice PDF generated successfully.", GeneratedFileRead.model_validate(generated_file).model_dump(mode="json"))


@router.get("/{invoice_id}/pdf")
def download_invoice_pdf_endpoint(
    invoice_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> FileResponse:
    file_path = get_latest_invoice_pdf_path(db, invoice_id)
    return FileResponse(path=file_path, filename=file_path.name, media_type="application/pdf")
