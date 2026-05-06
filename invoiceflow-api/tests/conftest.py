import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_invoice_api.db"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["UPLOAD_DIR"] = "storage/test_uploads"
os.environ["GENERATED_PDF_DIR"] = "storage/test_generated_pdfs"

from app.database import Base, engine, import_feature_models  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def clean_database():
    import_feature_models()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    Path("storage/test_uploads").mkdir(parents=True, exist_ok=True)
    Path("storage/test_generated_pdfs").mkdir(parents=True, exist_ok=True)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "demo@example.com",
            "full_name": "Demo User",
            "password": "password123",
        },
    )
    assert register_response.status_code == 200

    login_response = client.post(
        "/api/auth/login",
        json={"email": "demo@example.com", "password": "password123"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}
