from datetime import datetime, timedelta, timezone
import jwt
import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from config import SECRET, ALGORITHM, TOKEN_EXPIRY
from storage import get_user_by_id

security = HTTPBearer(auto_error=False)

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())

def verify_password(password, hashed_password):
    password = password.encode()
    return len(password) <= 72 and bcrypt.checkpw(password, hashed_password)

def public_user(user):
    return {key: user[key] for key in ('id', 'name', 'email')}

def auth_response(user, message):
    now = datetime.now(timezone.utc)
    token = jwt.encode({'sub': user['id'], 'iat': now, 'exp': now + timedelta(minutes=TOKEN_EXPIRY)}, SECRET, algorithm=ALGORITHM)
    return {'message': message, 'token': token, 'token_type': 'bearer', 'user': public_user(user)}

def unauthorized(message):
    return HTTPException(401, detail=message, headers={'WWW-Authenticate': 'Bearer'})

def current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials is None:
        raise unauthorized('Authentication required')
    try:
        payload = jwt.decode(credentials.credentials, SECRET, algorithms=[ALGORITHM], options={'require': ['sub', 'iat', 'exp']})
    except jwt.ExpiredSignatureError:
        raise unauthorized('Token expired')
    except jwt.InvalidTokenError:
        raise unauthorized('Invalid token')
    user = get_user_by_id(payload['sub'])
    if user is None:
        raise unauthorized('User not found')
    return public_user(user)
