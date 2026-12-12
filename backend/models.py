from pydantic import BaseModel, EmailStr, Field, field_validator


def normalize_email(email: EmailStr) -> str:
    return str(email).strip().lower()


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator('name')
    @classmethod
    def validate_name(cls, value):
        value = value.strip()
        if len(value) < 2:
            raise ValueError('Enter a valid name')
        return value

    @field_validator('password')
    @classmethod
    def validate_password(cls, value):
        if len(value.encode()) > 72:
            raise ValueError('Password cannot exceed 72 bytes')
        return value

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr

class AuthResponse(BaseModel):
    message: str
    token: str
    token_type: str = 'bearer'
    user: UserResponse

class CurrentUserResponse(BaseModel):
    user: UserResponse
