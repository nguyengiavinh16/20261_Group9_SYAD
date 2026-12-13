import hashlib
import secrets
from typing import Literal
from uuid import uuid4

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.fernet import Fernet, InvalidToken
from fastapi import Cookie, Depends, HTTPException, Response, status
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.accounts import User

_ph = PasswordHasher()
_serializer = URLSafeTimedSerializer(settings.APP_SECRET_KEY, salt="hs-auth-session")

SESSION_COOKIE_NAME = "hs_session"
GUEST_CART_COOKIE_NAME = "hs_guest_cart"
SESSION_MAX_AGE_SECONDS = 60 * 60 * 24 * 7  # 7 days


def hash_password(password: str) -> str:
    return _ph.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _ph.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def encrypt_secret(plaintext: str) -> str:
    f = Fernet(settings.fernet_key)
    return f.encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_secret(ciphertext: str) -> str:
    if not ciphertext:
        return ""
    f = Fernet(settings.fernet_key)
    try:
        return f.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        return ""


def generate_reset_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def set_session_cookie(response: Response, user: User, portal_type: Literal["storefront", "admin"]) -> None:
    payload = {"user_id": user.user_id, "role": user.role, "portal_type": portal_type}
    token = _serializer.dumps(payload)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
        max_age=SESSION_MAX_AGE_SECONDS,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")


def get_or_create_guest_session_id(
    response: Response,
    hs_guest_cart: str | None = Cookie(default=None),
) -> str:
    if hs_guest_cart and len(hs_guest_cart) >= 8:
        return hs_guest_cart
    new_id = str(uuid4())
    response.set_cookie(
        key=GUEST_CART_COOKIE_NAME,
        value=new_id,
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
        max_age=60 * 60 * 24 * 30,
        path="/",
    )
    return new_id


def decode_session_cookie(raw_cookie: str | None) -> dict | None:
    if not raw_cookie:
        return None
    try:
        data = _serializer.loads(raw_cookie, max_age=SESSION_MAX_AGE_SECONDS)
        if isinstance(data, dict) and "user_id" in data:
            return data
    except (BadSignature, SignatureExpired):
        return None
    return None


def get_current_user_optional(
    hs_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> User | None:
    payload = decode_session_cookie(hs_session)
    if not payload:
        return None
    user = db.get(User, payload["user_id"])
    return user


def require_customer(
    user: User | None = Depends(get_current_user_optional),
) -> User:
    if not user or user.role != "customer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Customer authentication is required.",
        )
    return user


def require_owner(
    user: User | None = Depends(get_current_user_optional),
) -> User:
    if not user or user.role != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Owner/administrator authentication is required.",
        )
    return user
