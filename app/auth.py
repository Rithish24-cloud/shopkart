import os
import hmac
import hashlib
import base64
import time
from typing import Optional
from passlib.context import CryptContext
from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
TOKEN_TTL_SECONDS = 60 * 60 * 24  # 24 hours


def _secret() -> str:
    return os.getenv("SECRET_KEY", "dev-secret-key")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def _sign(message: str) -> str:
    return hmac.new(
        _secret().encode(),
        message.encode(),
        hashlib.sha256,
    ).hexdigest()


def create_token(user_id: int) -> str:
    exp = int(time.time()) + TOKEN_TTL_SECONDS
    payload = f"{user_id}:{exp}"
    signature = _sign(payload)
    token_raw = f"{payload}:{signature}"
    return base64.urlsafe_b64encode(token_raw.encode()).decode()


def verify_token(token: str) -> int:
    try:
        decoded = base64.urlsafe_b64decode(token.encode()).decode()
        user_id_str, exp_str, signature = decoded.split(":")
        payload = f"{user_id_str}:{exp_str}"
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token format")

    expected_signature = _sign(payload)
    if not hmac.compare_digest(signature, expected_signature):
        raise HTTPException(status_code=401, detail="Invalid token signature")

    if int(exp_str) < int(time.time()):
        raise HTTPException(status_code=401, detail="Token expired")

    return int(user_id_str)


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing authorization token")

    token = authorization.replace("Bearer ", "").strip()
    user_id = verify_token(token)

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
