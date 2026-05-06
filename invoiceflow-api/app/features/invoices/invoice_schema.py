from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.features.invoice_items.invoice_item_schema import InvoiceItemCreate, InvoiceItemRead


class InvoiceBase(BaseModel):
    invoice_number: str = Field(min_length=1, max_length=120)
    customer_id: str
    invoice_date: date
    due_date: date | None = None
    notes: str | None = None


class InvoiceCreate(InvoiceBase):
    items: list[InvoiceItemCreate] = Field(min_length=1)


class InvoiceUpdate(BaseModel):
    due_date: date | None = None
    status: str | None = Field(default=None, max_length=50)
    notes: str | None = None


class InvoiceRead(InvoiceBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    subtotal: Decimal
    tax_total: Decimal
    discount_total: Decimal
    grand_total: Decimal
    status: str
    created_at: datetime
    updated_at: datetime
    items: list[InvoiceItemRead] = []
