from typing import Optional
from jose import JWTError, jwt
from datetime import datetime, timezone, timedelta
import bcrypt
from passlib.context import CryptContext


SECRET_KEY = "my-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

async def hash_password(plain_password: str):
    pwd_context = CryptContext(schemes=bcrypt)
    hashed_password = pwd_context.hash(plain_password)
    return hashed_password

async def verify_password(hashed_password: str, plain_password: str):
    pwd_context = CryptContext(schemes=bcrypt)
    is_valid = pwd_context.verify(hashed_password, plain_password)
    return is_valid

async def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode['exp'] = expire
    access_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return access_token

async def verify_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
        return payload
    
    except JWTError:
        return None

