import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.exceptions import ValidationException

ALLOWED_EXCEL_EXTENSIONS = {".xlsx"}


def ensure_allowed_excel_file(filename: str) -> None:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXCEL_EXTENSIONS:
        raise ValidationException(
            "Only .xlsx Excel files are supported.",
            details={"filename": filename, "allowed_extensions": sorted(ALLOWED_EXCEL_EXTENSIONS)},
        )


def build_safe_file_name(original_filename: str) -> str:
    suffix = Path(original_filename).suffix.lower()
    stem = Path(original_filename).stem.replace(" ", "_")[:80]
    return f"{uuid4()}_{stem}{suffix}"


def save_upload_file(upload_file: UploadFile, destination_dir: str) -> Path:
    ensure_allowed_excel_file(upload_file.filename or "")
    destination = Path(destination_dir)
    destination.mkdir(parents=True, exist_ok=True)

    saved_file_path = destination / build_safe_file_name(upload_file.filename or "upload.xlsx")
    with saved_file_path.open("wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)

    return saved_file_path
