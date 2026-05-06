from sqlalchemy.orm import Session

from app.features.audit_logs.audit_log_model import AuditLogModel


def create_audit_log(
    db: Session,
    action: str,
    entity_type: str,
    entity_id: str | None = None,
    user_id: str | None = None,
    description: str | None = None,
) -> AuditLogModel:
    audit_log = AuditLogModel(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        description=description,
    )
    db.add(audit_log)
    db.flush()
    return audit_log


def list_audit_logs(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[AuditLogModel], int]:
    query = db.query(AuditLogModel).order_by(AuditLogModel.created_at.desc())
    return query.offset(skip).limit(limit).all(), query.count()
