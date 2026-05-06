from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.features.import_batches.import_batch_crud import (
    get_import_batch_by_id,
    import_invoices_from_excel,
    list_import_batch_errors,
    list_import_batches,
)
from app.features.import_batches.import_batch_schema import ImportBatchErrorRead, ImportBatchRead
from app.features.users.user_model import UserModel
from app.utilities.response_builder import build_list_response, build_success_response

router = APIRouter(prefix="/import-batches", tags=["Import Batches"])


@router.post("/invoices")
def import_invoice_excel_endpoint(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    batch = import_invoices_from_excel(db, file, current_user.id)
    return build_success_response("Invoice import processed.", ImportBatchRead.model_validate(batch).model_dump(mode="json"))


@router.get("")
def list_import_batches_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    batches, total = list_import_batches(db, skip, limit)
    data = [ImportBatchRead.model_validate(batch).model_dump(mode="json") for batch in batches]
    return build_list_response("Import batches loaded successfully.", data, total, skip, limit)


@router.get("/{batch_id}")
def get_import_batch_endpoint(
    batch_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    from app.exceptions import NotFoundException

    batch = get_import_batch_by_id(db, batch_id)
    if batch is None:
        raise NotFoundException("Import batch not found.")
    return build_success_response("Import batch loaded successfully.", ImportBatchRead.model_validate(batch).model_dump(mode="json"))


@router.get("/{batch_id}/errors")
def list_import_batch_errors_endpoint(
    batch_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    errors = list_import_batch_errors(db, batch_id)
    data = [ImportBatchErrorRead.model_validate(error).model_dump(mode="json") for error in errors]
    return build_success_response("Import batch errors loaded successfully.", data)
