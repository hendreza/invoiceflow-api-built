from pydantic import BaseModel


class HealthRead(BaseModel):
    app: str
    version: str
    environment: str
    database: str
