from sqlalchemy.orm import Session

from app.exceptions import UnauthorizedException
from app.features.auth.auth_schema import LoginRequest, RegisterRequest, TokenData
from app.features.users.user_crud import create_user, get_user_by_email
from app.features.users.user_schema import UserRead
from app.utilities.security import create_access_token, verify_password


def register_new_user(db: Session, payload: RegisterRequest):
    return create_user(db, payload)


def authenticate_user(db: Session, payload: LoginRequest):
    user = get_user_by_email(db, payload.email)
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise UnauthorizedException("Invalid email or password.")
    if not user.is_active:
        raise UnauthorizedException("User account is inactive.")
    return user


def login_user(db: Session, payload: LoginRequest) -> TokenData:
    user = authenticate_user(db, payload)
    access_token = create_access_token(subject=user.id)
    return TokenData(access_token=access_token, user=UserRead.model_validate(user))
