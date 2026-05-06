from sqlalchemy.orm import Session

from app.exceptions import ConflictException
from app.features.users.user_model import UserModel
from app.features.users.user_schema import UserCreate
from app.utilities.security import hash_password


def get_user_by_id(db: Session, user_id: str) -> UserModel | None:
    return db.query(UserModel).filter(UserModel.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> UserModel | None:
    return db.query(UserModel).filter(UserModel.email == email.lower()).first()


def create_user(db: Session, payload: UserCreate) -> UserModel:
    existing_user = get_user_by_email(db, payload.email)
    if existing_user:
        raise ConflictException("A user with this email already exists.")

    user = UserModel(
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
