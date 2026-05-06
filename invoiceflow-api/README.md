# InvoiceFlow API

InvoiceFlow API is a FastAPI-based invoice processing application. It imports invoice rows from Excel, validates the data, stores invoices in a database, generates invoice PDFs, and exposes protected API endpoints for managing customers, invoices, imports, generated files, and audit logs.

## Features

- FastAPI application with feature-based folder structure
- JWT authentication with register, login, and current-user endpoints
- Customer CRUD endpoints
- Invoice CRUD endpoints with calculated totals
- Excel invoice import using `.xlsx` files
- Import batch tracking with row-level validation errors
- PDF invoice generation and download endpoints
- Generated file tracking
- Audit logging for important actions
- PostgreSQL-ready SQLAlchemy models
- SQLite local fallback for quick demos
- Docker and Docker Compose setup
- GitHub Actions CI workflow
- Unit and integration test structure

## Tech Stack

- Python 3.11+
- FastAPI
- SQLAlchemy
- PostgreSQL / SQLite
- Pydantic v2
- OpenPyXL
- ReportLab
- Pytest
- Docker

## Project Structure

```txt
invoice-api/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── exceptions.py
│   ├── dependencies.py
│   ├── features/
│   └── utilities/
├── tests/
├── docs/
├── scripts/
├── storage/
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Quick Start

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows PowerShell
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create your environment file

```bash
cp .env.example .env
```

For a quick local SQLite demo, set this in `.env`:

```env
DATABASE_URL=sqlite:///./invoice_api.db
```

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

Open the API docs:

```txt
http://localhost:8000/docs
```

## Docker Start

```bash
cp .env.example .env
docker compose up --build
```

The API will run at:

```txt
http://localhost:8000
```

PostgreSQL is exposed on host port `5434`.

## Demo Login Flow

Register:

```json
POST /api/auth/register
{
  "email": "demo@example.com",
  "full_name": "Demo User",
  "password": "password123"
}
```

Login:

```json
POST /api/auth/login
{
  "email": "demo@example.com",
  "password": "password123"
}
```

Use the returned token as:

```txt
Authorization: Bearer <access_token>
```

## Excel Import Format

The default import sheet is named:

```txt
invoice info
```

Required columns:

```txt
invoice_number
invoice_date
name
last_name
phone
email
location
description
unit_price
quantity
total
```

Upload the Excel file:

```txt
POST /api/import-batches/invoices
```

## Main API Endpoints

```txt
GET    /api/health
POST   /api/auth/register
POST   /api/auth/login
GET    /api/auth/me

POST   /api/customers
GET    /api/customers
GET    /api/customers/{customer_id}
PUT    /api/customers/{customer_id}
DELETE /api/customers/{customer_id}

POST   /api/invoices
GET    /api/invoices
GET    /api/invoices/{invoice_id}
PUT    /api/invoices/{invoice_id}
DELETE /api/invoices/{invoice_id}
POST   /api/invoices/{invoice_id}/generate-pdf
GET    /api/invoices/{invoice_id}/pdf

POST   /api/import-batches/invoices
GET    /api/import-batches
GET    /api/import-batches/{batch_id}
GET    /api/import-batches/{batch_id}/errors

GET    /api/generated-files
GET    /api/generated-files/{generated_file_id}/download
GET    /api/audit-logs
```

## Tests

```bash
pytest
```

## Useful Make Commands

```bash
make install
make run
make test
make lint
make format
make docker-up
make docker-down
make seed
```

## Portfolio Notes

This project is designed to show practical backend skill:

- clean feature-based architecture
- real-world file upload flow
- relational database modelling
- auth and protected routes
- PDF generation
- testing and CI
- Dockerized deployment
- useful documentation

## Future Improvements

- Add Alembic migration revisions
- Add role-based permissions
- Add invoice email sending
- Add company profile settings for PDF branding
- Add background job processing for large imports
- Add S3-compatible file storage
- Add frontend dashboard
