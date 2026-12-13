import os
import secrets
from dotenv import load_dotenv

load_dotenv()
SECRET = os.getenv("JWT_SECRET")
if not SECRET:
    if os.getenv("ENVIRONMENT") == "production":
        raise RuntimeError("JWT_SECRET must be set in production")
    SECRET = secrets.token_hex(32)

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://fastapi:local-dev-password@localhost:5432/fastapi_auth",
)
NEON_DATABASE_URL = os.getenv("NEON_DATABASE_URL")
ALGORITHM = "HS256"
TOKEN_EXPIRY = 60
