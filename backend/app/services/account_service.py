from datetime import timedelta
import re

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import generate_reset_token, hash_password, hash_token, verify_password
from app.models.accounts import Customer, PasswordResetToken, User, utcnow
from app.models.cart import Cart, CartItem
from app.models.orders import SelectedOption
from app.schemas.accounts import (
    CustomerShippingUpdateSchema,
    LoginRequest,
    OwnerPasswordChangeSchema,
    OwnerProfileUpdateSchema,
    PasswordResetConfirmSchema,
    RegisterRequest,
)
from app.services.notification_service import send_notification

VN_PHONE_RE = re.compile(r"^(0|\+84)\d{8,11}$")


def register_customer(db: Session, payload: RegisterRequest) -> User:
    existing = db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered. Please log in instead.",
        )

    user = User(
        full_name=payload.full_name,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        role="customer",
    )
    db.add(user)
    db.flush()
    db.add(Customer(user_id=user.user_id))
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, payload: LoginRequest, guest_session_id: str | None = None) -> User:
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if payload.portal_type == "storefront" and user.role != "customer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if payload.portal_type == "admin" and user.role != "owner":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if user.role == "customer" and guest_session_id:
        _merge_guest_cart(db, user.user_id, guest_session_id)

    return user


def _merge_guest_cart(db: Session, customer_id: int, guest_session_id: str) -> None:
    guest_cart = db.scalar(select(Cart).where(Cart.session_id == guest_session_id))
    if not guest_cart or not guest_cart.items:
        return
    customer_cart = db.scalar(select(Cart).where(Cart.customer_id == customer_id))
    if not customer_cart:
        guest_cart.customer_id = customer_id
        guest_cart.session_id = None
        db.commit()
        return

    for item in list(guest_cart.items):
        new_item = CartItem(
            cart_id=customer_cart.cart_id,
            product_id=item.product_id,
            quantity=min(item.quantity, max(1, item.product.available_stock)),
        )
        db.add(new_item)
        db.flush()
        for opt in item.selected_options:
            db.add(
                SelectedOption(
                    option_id=opt.option_id,
                    cart_item_id=new_item.cart_item_id,
                    option_name=opt.option_name,
                    value=opt.value,
                    surcharge=opt.surcharge,
                )
            )
    db.delete(guest_cart)
    db.commit()


def request_password_reset(db: Session, email: str) -> str | None:
    user = db.scalar(select(User).where(User.email == email.lower()))
    if not user:
        return None
    raw_token = generate_reset_token()
    token_row = PasswordResetToken(
        user_id=user.user_id,
        token_hash=hash_token(raw_token),
        expires_at=utcnow() + timedelta(minutes=settings.TOKEN_EXPIRY_MINUTES),
        used=False,
    )
    db.add(token_row)
    db.commit()
    reset_url = f"{settings.FRONTEND_BASE_URL}/reset-password?token={raw_token}"
    send_notification(db, user.email, "password_reset", {"reset_url": reset_url})
    return raw_token


def validate_reset_token(db: Session, raw_token: str) -> bool:
    token_row = db.scalar(select(PasswordResetToken).where(PasswordResetToken.token_hash == hash_token(raw_token)))
    return bool(token_row and token_row.is_valid())


def reset_password(db: Session, payload: PasswordResetConfirmSchema) -> None:
    if payload.new_password != payload.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match.")
    token_row = db.scalar(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == hash_token(payload.token))
    )
    if not token_row or not token_row.is_valid():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset link is invalid or has expired.",
        )
    token_row.user.password_hash = hash_password(payload.new_password)
    token_row.used = True
    db.commit()


def update_owner_profile(db: Session, owner: User, payload: OwnerProfileUpdateSchema) -> User:
    if not VN_PHONE_RE.match(payload.phone.strip()):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Vietnamese phone number format.")
    duplicate = db.scalar(
        select(User).where(User.email == str(payload.email).lower(), User.user_id != owner.user_id)
    )
    if duplicate:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already used by another account.")
    owner.full_name = payload.full_name
    owner.email = str(payload.email).lower()
    owner.phone = payload.phone.strip()
    db.commit()
    db.refresh(owner)
    return owner


def change_owner_password(db: Session, owner: User, payload: OwnerPasswordChangeSchema) -> None:
    if not verify_password(payload.current_password, owner.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")
    if payload.new_password != payload.confirm_new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New passwords do not match.")
    owner.password_hash = hash_password(payload.new_password)
    db.commit()


def update_customer_shipping(db: Session, customer_user: User, payload: CustomerShippingUpdateSchema) -> Customer:
    profile = db.get(Customer, customer_user.user_id)
    if not profile:
        profile = Customer(user_id=customer_user.user_id)
        db.add(profile)
    profile.address_line = payload.address_line
    profile.ward = payload.ward
    profile.province = payload.province
    db.commit()
    db.refresh(profile)
    return profile
