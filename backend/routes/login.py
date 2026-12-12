from fastapi import APIRouter
from models import LoginRequest, AuthResponse, normalize_email
from storage import get_user_by_email
from security import verify_password, auth_response, unauthorized

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post('/login', response_model=AuthResponse)
def login(request: LoginRequest):
    user = get_user_by_email(normalize_email(request.email))
    if not user or not verify_password(request.password, user['password']):
        raise unauthorized('Invalid email or password')
    return auth_response(user, 'Login successful')
