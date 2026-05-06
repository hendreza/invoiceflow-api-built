from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.config import get_settings

settings = get_settings()

connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(settings.database_url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def import_feature_models() -> None:
    """Import models so SQLAlchemy registers all tables on Base.metadata."""

    from app.features.audit_logs import audit_log_model  # noqa: F401
    from app.features.customers import customer_model  # noqa: F401
    from app.features.generated_files import generated_file_model  # noqa: F401
    from app.features.import_batches import import_batch_model  # noqa: F401
    from app.features.invoice_items import invoice_item_model  # noqa: F401
    from app.features.invoices import invoice_model  # noqa: F401
    from app.features.users import user_model  # noqa: F401


def init_database() -> None:
    """Create database tables for local/demo use.

    Production deployments should use Alembic migrations. This is kept here so
    the project can run quickly as a portfolio/demo app.
    """

    import_feature_models()
    Base.metadata.create_all(bind=engine)


def get_db_session() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
