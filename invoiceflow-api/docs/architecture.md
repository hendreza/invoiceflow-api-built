# Architecture

InvoiceFlow API uses a feature-based FastAPI structure. Each feature owns its route, CRUD/business logic, schema, and model files.

## Request Flow

```txt
HTTP request
→ feature route
→ CRUD/business function
→ database/utilities
→ schema serialization
→ response builder
```

Routes should stay thin. Business logic, validation, database checks, and file handling belong in CRUD and utilities.

## Core Workflows

### Excel Import

```txt
Upload .xlsx
→ save original file
→ parse workbook
→ validate rows
→ create import batch
→ create customers
→ create invoices
→ create invoice items
→ store row errors
→ return import summary
```

### PDF Generation

```txt
Invoice ID
→ load invoice + customer + items
→ generate PDF file
→ store generated file record
→ update invoice status
→ return file metadata
```

## Database Tables

- users
- customers
- invoices
- invoice_items
- import_batches
- import_batch_errors
- generated_files
- audit_logs
