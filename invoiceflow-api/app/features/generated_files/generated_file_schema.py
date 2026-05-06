from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GeneratedFileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    invoice_id: str
    file_name: str
    file_path: str
    file_type: str
    created_at: datetime
