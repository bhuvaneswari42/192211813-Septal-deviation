from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

# SECRET_KEY should be in an env variable in production
# Generated using: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY = "oXr0UvxQjRa0r59rY0bFUEuxGEwEVAKAP2YYOGbQavg" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Switch to pbkdf2_sha256 to avoid bcrypt 72 byte limit issues on Windows/Passlib
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

import hashlib

def verify_password(plain_password, hashed_password):
    # Always hash with SHA256 first to avoid bcrypt 72 byte limit and handle potential library incompatibilities
    plain_password = hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    print(f"DEBUG: Hashing password of length {len(password)}")
    # Always hash with SHA256 first
    password = hashlib.sha256(password.encode("utf-8")).hexdigest()
    try:
        return pwd_context.hash(password)
    except Exception as e:
        print(f"DEBUG: Error hashing password: {e}")
        raise e

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
