# Excel Import Format

The workbook must contain a sheet named:

```txt
invoice info
```

## Required Columns

| Column | Description | Example |
|---|---|---|
| `invoice_number` | Unique invoice number | `INV-0001` |
| `invoice_date` | Invoice date | `2026-04-20` |
| `name` | Customer first name | `Sarah` |
| `last_name` | Customer last name | `Jacobs` |
| `phone` | Customer phone number | `0721234567` |
| `email` | Customer email | `sarah@example.com` |
| `location` | Billing location/address | `Centurion` |
| `description` | Invoice item description | `Training` |
| `unit_price` | Price per item | `45.00` |
| `quantity` | Quantity sold | `2` |
| `total` | Expected row total | `90.00` |

## Validation Rules

- Required columns must exist.
- Quantity must be greater than zero.
- Unit price cannot be negative.
- Total must equal `unit_price * quantity`.
- Duplicate invoice numbers are rejected.
