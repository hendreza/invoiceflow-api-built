from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.dependencies import get_db
from app.features.health.health_schema import HealthRead
from app.utilities.response_builder import build_success_response

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
def get_health(db: Session = Depends(get_db)) -> dict:
    settings = get_settings()
    db.execute(text("SELECT 1"))
    data = HealthRead(
        app=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        database="connected",
    )
    return build_success_response("API is healthy.", data.model_dump(mode="json"))
