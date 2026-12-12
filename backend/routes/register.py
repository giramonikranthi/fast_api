from uuid import uuid4
from fastapi import APIRouter, HTTPException
from models import RegisterRequest, AuthResponse, normalize_email
from storage import create_user
from security import hash_password, auth_response

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post('/register', status_code=201, response_model=AuthResponse)
def register(request: RegisterRequest):
    email = normalize_email(request.email)
    user = {'id': str(uuid4()), 'name': request.name, 'email': email, 'password': hash_password(request.password)}
    if not create_user(user):
        raise HTTPException(409, detail='Email already registered')
    return auth_response(user, 'Registration successful')
