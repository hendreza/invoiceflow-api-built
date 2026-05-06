from datetime import date, timedelta
from decimal import Decimal

from app.database import SessionLocal, init_database
from app.features.auth.auth_schema import RegisterRequest
from app.features.auth.auth_crud import register_new_user
from app.features.customers.customer_crud import create_customer
from app.features.customers.customer_schema import CustomerCreate
from app.features.invoices.invoice_crud import create_invoice
from app.features.invoices.invoice_schema import InvoiceCreate
from app.features.invoice_items.invoice_item_schema import InvoiceItemCreate


def seed_demo_data() -> None:
    init_database()
    db = SessionLocal()
    try:
        try:
            user = register_new_user(
                db,
                RegisterRequest(email="demo@example.com", full_name="Demo User", password="password123"),
            )
        except Exception:
            from app.features.users.user_crud import get_user_by_email

            user = get_user_by_email(db, "demo@example.com")

        try:
            customer = create_customer(
                db,
                CustomerCreate(
                    name="Sarah Jacobs",
                    email="sarah.jacobs@example.com",
                    phone="0721234567",
                    billing_address="Centurion",
                ),
            )
        except Exception:
            from app.features.customers.customer_crud import get_customer_by_email

            customer = get_customer_by_email(db, "sarah.jacobs@example.com")

        try:
            create_invoice(
                db,
                InvoiceCreate(
                    invoice_number="DEMO-001",
                    customer_id=customer.id,
                    invoice_date=date.today(),
                    due_date=date.today() + timedelta(days=30),
                    notes="Seeded demo invoice.",
                    items=[
                        InvoiceItemCreate(
                            description="Demo service",
                            quantity=Decimal("2"),
                            unit_price=Decimal("150"),
                            tax_rate=Decimal("15"),
                            discount=Decimal("0"),
                        )
                    ],
                ),
                user.id if user else None,
            )
        except Exception:
            pass
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
    print("Demo data seeded.")
