# Database Schema

## users

Stores application users and login information.

## customers

Stores billing recipients.

## invoices

Stores invoice headers, customer relationship, totals, dates, status, and notes.

## invoice_items

Stores invoice line items linked to invoices.

## import_batches

Stores metadata about Excel uploads.

## import_batch_errors

Stores row-level validation/import errors.

## generated_files

Tracks generated invoice PDFs.

## audit_logs

Tracks important user actions.
