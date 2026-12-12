from fastapi import APIRouter, Depends
from models import CurrentUserResponse
from security import current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.get('/me', response_model=CurrentUserResponse)
def me(user: dict = Depends(current_user)):
    return {'user': user}
