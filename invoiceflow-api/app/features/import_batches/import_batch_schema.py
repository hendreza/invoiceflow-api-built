from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ImportBatchErrorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    import_batch_id: str
    row_number: int
    error_message: str
    raw_row_data: str | None
    created_at: datetime


class ImportBatchRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    file_name: str
    file_path: str
    total_rows: int
    successful_rows: int
    failed_rows: int
    status: str
    created_by_id: str | None
    created_at: datetime
    errors: list[ImportBatchErrorRead] = []
