from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.features.auth.auth_crud import login_user, register_new_user
from app.features.auth.auth_schema import LoginRequest, RegisterRequest
from app.features.users.user_model import UserModel
from app.features.users.user_schema import UserRead
from app.utilities.response_builder import build_success_response

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register_user(payload: RegisterRequest, db: Session = Depends(get_db)) -> dict:
    user = register_new_user(db, payload)
    return build_success_response("User registered successfully.", UserRead.model_validate(user).model_dump(mode="json"))


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict:
    token_data = login_user(db, payload)
    return build_success_response("Login successful.", token_data.model_dump(mode="json"))


@router.get("/me")
def get_my_profile(current_user: UserModel = Depends(get_current_user)) -> dict:
    return build_success_response("Current user loaded.", UserRead.model_validate(current_user).model_dump(mode="json"))
