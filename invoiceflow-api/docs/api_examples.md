# API Examples

## Register

```http
POST /api/auth/register
```

```json
{
  "email": "demo@example.com",
  "full_name": "Demo User",
  "password": "password123"
}
```

## Login

```http
POST /api/auth/login
```

```json
{
  "email": "demo@example.com",
  "password": "password123"
}
```

## Create Customer

```http
POST /api/customers
Authorization: Bearer <token>
```

```json
{
  "name": "Sarah Jacobs",
  "email": "sarah.jacobs@example.com",
  "phone": "0721234567",
  "billing_address": "Centurion"
}
```

## Create Invoice

```http
POST /api/invoices
Authorization: Bearer <token>
```

```json
{
  "invoice_number": "INV-100",
  "customer_id": "customer-uuid",
  "invoice_date": "2026-01-01",
  "due_date": "2026-01-31",
  "notes": "Thank you for your business.",
  "items": [
    {
      "description": "Consulting",
      "quantity": "2",
      "unit_price": "100",
      "tax_rate": "15",
      "discount": "0"
    }
  ]
}
```

## Import Excel

```http
POST /api/import-batches/invoices
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

Form field:

```txt
file: invoice.xlsx
```
