from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.features.generated_files.generated_file_crud import get_generated_file_path, list_generated_files
from app.features.generated_files.generated_file_schema import GeneratedFileRead
from app.features.users.user_model import UserModel
from app.utilities.response_builder import build_list_response

router = APIRouter(prefix="/generated-files", tags=["Generated Files"])


@router.get("")
def list_generated_files_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    files, total = list_generated_files(db, skip, limit)
    data = [GeneratedFileRead.model_validate(file).model_dump(mode="json") for file in files]
    return build_list_response("Generated files loaded successfully.", data, total, skip, limit)


@router.get("/{generated_file_id}/download")
def download_generated_file_endpoint(
    generated_file_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> FileResponse:
    file_path = get_generated_file_path(db, generated_file_id)
    return FileResponse(path=file_path, filename=file_path.name, media_type="application/pdf")
