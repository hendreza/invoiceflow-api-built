from sqlalchemy.orm import Session

from app.exceptions import ConflictException, NotFoundException
from app.features.customers.customer_model import CustomerModel
from app.features.customers.customer_schema import CustomerCreate, CustomerUpdate


def get_customer_by_id(db: Session, customer_id: str) -> CustomerModel | None:
    return db.query(CustomerModel).filter(CustomerModel.id == customer_id).first()


def get_customer_by_email(db: Session, email: str) -> CustomerModel | None:
    return db.query(CustomerModel).filter(CustomerModel.email == email.lower()).first()


def list_customers(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[CustomerModel], int]:
    query = db.query(CustomerModel).order_by(CustomerModel.created_at.desc())
    return query.offset(skip).limit(limit).all(), query.count()


def create_customer(db: Session, payload: CustomerCreate) -> CustomerModel:
    if get_customer_by_email(db, payload.email):
        raise ConflictException("A customer with this email already exists.")

    customer = CustomerModel(**payload.model_dump())
    customer.email = customer.email.lower()
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def update_customer(db: Session, customer_id: str, payload: CustomerUpdate) -> CustomerModel:
    customer = get_customer_by_id(db, customer_id)
    if customer is None:
        raise NotFoundException("Customer not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "email" in update_data and update_data["email"]:
        existing_customer = get_customer_by_email(db, update_data["email"])
        if existing_customer and existing_customer.id != customer.id:
            raise ConflictException("A customer with this email already exists.")
        update_data["email"] = update_data["email"].lower()

    for field, value in update_data.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer_id: str) -> None:
    customer = get_customer_by_id(db, customer_id)
    if customer is None:
        raise NotFoundException("Customer not found.")

    db.delete(customer)
    db.commit()
