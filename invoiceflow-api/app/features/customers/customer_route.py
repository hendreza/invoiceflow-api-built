from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.features.customers.customer_crud import create_customer, delete_customer, get_customer_by_id, list_customers, update_customer
from app.features.customers.customer_schema import CustomerCreate, CustomerRead, CustomerUpdate
from app.features.users.user_model import UserModel
from app.utilities.response_builder import build_list_response, build_success_response

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("")
def create_customer_endpoint(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    customer = create_customer(db, payload)
    return build_success_response("Customer created successfully.", CustomerRead.model_validate(customer).model_dump(mode="json"))


@router.get("")
def list_customers_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    customers, total = list_customers(db, skip, limit)
    data = [CustomerRead.model_validate(customer).model_dump(mode="json") for customer in customers]
    return build_list_response("Customers loaded successfully.", data, total, skip, limit)


@router.get("/{customer_id}")
def get_customer_endpoint(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    customer = get_customer_by_id(db, customer_id)
    if customer is None:
        from app.exceptions import NotFoundException

        raise NotFoundException("Customer not found.")
    return build_success_response("Customer loaded successfully.", CustomerRead.model_validate(customer).model_dump(mode="json"))


@router.put("/{customer_id}")
def update_customer_endpoint(
    customer_id: str,
    payload: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    customer = update_customer(db, customer_id, payload)
    return build_success_response("Customer updated successfully.", CustomerRead.model_validate(customer).model_dump(mode="json"))


@router.delete("/{customer_id}")
def delete_customer_endpoint(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    delete_customer(db, customer_id)
    return build_success_response("Customer deleted successfully.")
