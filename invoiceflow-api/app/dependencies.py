from collections.abc import Generator

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db_session
from app.exceptions import UnauthorizedException
from app.features.users.user_crud import get_user_by_id
from app.features.users.user_model import UserModel
from app.utilities.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_db() -> Generator[Session, None, None]:
    yield from get_db_session()


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> UserModel:
    token_payload = decode_access_token(token)
    user_id = token_payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid access token.")

    user = get_user_by_id(db, user_id)
    if user is None or not user.is_active:
        raise UnauthorizedException("User is not active or no longer exists.")

    return user
