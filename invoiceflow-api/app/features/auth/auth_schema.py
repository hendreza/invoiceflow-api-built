from pydantic import BaseModel, EmailStr, Field

from app.features.users.user_schema import UserCreate, UserRead


class RegisterRequest(UserCreate):
    pass


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class TokenData(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
