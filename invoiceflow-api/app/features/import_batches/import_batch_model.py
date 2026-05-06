from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


def uuid_str() -> str:
    return str(uuid4())


class ImportBatchModel(Base):
    __tablename__ = "import_batches"

    id = Column(String(36), primary_key=True, default=uuid_str)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(1000), nullable=False)
    total_rows = Column(Integer, default=0, nullable=False)
    successful_rows = Column(Integer, default=0, nullable=False)
    failed_rows = Column(Integer, default=0, nullable=False)
    status = Column(String(80), default="processing", nullable=False)
    created_by_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    created_by = relationship("UserModel", back_populates="import_batches")
    errors = relationship("ImportBatchErrorModel", back_populates="import_batch", cascade="all, delete-orphan")


class ImportBatchErrorModel(Base):
    __tablename__ = "import_batch_errors"

    id = Column(String(36), primary_key=True, default=uuid_str)
    import_batch_id = Column(String(36), ForeignKey("import_batches.id", ondelete="CASCADE"), nullable=False, index=True)
    row_number = Column(Integer, nullable=False)
    error_message = Column(Text, nullable=False)
    raw_row_data = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    import_batch = relationship("ImportBatchModel", back_populates="errors")
