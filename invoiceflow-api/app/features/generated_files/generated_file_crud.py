from pathlib import Path

from sqlalchemy.orm import Session

from app.exceptions import NotFoundException
from app.features.generated_files.generated_file_model import GeneratedFileModel


def get_generated_file_by_id(db: Session, generated_file_id: str) -> GeneratedFileModel | None:
    return db.query(GeneratedFileModel).filter(GeneratedFileModel.id == generated_file_id).first()


def list_generated_files(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[GeneratedFileModel], int]:
    query = db.query(GeneratedFileModel).order_by(GeneratedFileModel.created_at.desc())
    return query.offset(skip).limit(limit).all(), query.count()


def get_generated_file_path(db: Session, generated_file_id: str) -> Path:
    generated_file = get_generated_file_by_id(db, generated_file_id)
    if generated_file is None:
        raise NotFoundException("Generated file not found.")

    file_path = Path(generated_file.file_path)
    if not file_path.exists():
        raise NotFoundException("Generated file is missing from storage.")

    return file_path
