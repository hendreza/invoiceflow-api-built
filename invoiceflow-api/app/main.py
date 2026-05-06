from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_database
from app.exceptions import register_exception_handlers
from app.features.audit_logs.audit_log_route import router as audit_log_router
from app.features.auth.auth_route import router as auth_router
from app.features.customers.customer_route import router as customer_router
from app.features.generated_files.generated_file_route import router as generated_file_router
from app.features.health.health_route import router as health_router
from app.features.import_batches.import_batch_route import router as import_batch_router
from app.features.invoices.invoice_route import router as invoice_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(health_router, prefix="/api")
    app.include_router(auth_router, prefix="/api")
    app.include_router(customer_router, prefix="/api")
    app.include_router(invoice_router, prefix="/api")
    app.include_router(import_batch_router, prefix="/api")
    app.include_router(generated_file_router, prefix="/api")
    app.include_router(audit_log_router, prefix="/api")

    return app


app = create_app()
