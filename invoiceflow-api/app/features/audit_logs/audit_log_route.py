from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.features.audit_logs.audit_log_crud import list_audit_logs
from app.features.audit_logs.audit_log_schema import AuditLogRead
from app.features.users.user_model import UserModel
from app.utilities.response_builder import build_list_response

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("")
def list_audit_logs_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    audit_logs, total = list_audit_logs(db, skip, limit)
    data = [AuditLogRead.model_validate(audit_log).model_dump(mode="json") for audit_log in audit_logs]
    return build_list_response("Audit logs loaded successfully.", data, total, skip, limit)
