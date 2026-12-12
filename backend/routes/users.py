from fastapi import APIRouter
from storage import list_users
from security import public_user

router = APIRouter(
    prefix="/api/auth",
    tags=["Users"]
)


@router.get("/users")
def get_users():
    users = list_users()
    return {
        "total_users": len(users),
        "users": [public_user(user) for user in users],
    }