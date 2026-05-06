from app.database import SessionLocal, init_database
from app.features.invoices.invoice_crud import generate_pdf_for_invoice, list_invoices


if __name__ == "__main__":
    init_database()
    db = SessionLocal()
    try:
        invoices, _ = list_invoices(db, 0, 1)
        if not invoices:
            print("No invoices found. Run: python scripts/seed_demo_data.py")
        else:
            generated_file = generate_pdf_for_invoice(db, invoices[0].id)
            print(f"Generated: {generated_file.file_path}")
    finally:
        db.close()
