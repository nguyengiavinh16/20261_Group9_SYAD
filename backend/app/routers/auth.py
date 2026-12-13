from fastapi import APIRouter, Cookie, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    clear_session_cookie,
    get_current_user_optional,
    require_customer,
    require_owner,
    set_session_cookie,
)
from app.models.accounts import User
from app.schemas.accounts import (
    CustomerShippingUpdateSchema,
    LoginRequest,
    OwnerPasswordChangeSchema,
    OwnerProfileUpdateSchema,
    PasswordResetConfirmSchema,
    PasswordResetRequestSchema,
    RegisterRequest,
)
from app.serializers import serialize_user
from app.services import account_service

router = APIRouter(tags=["Account & Auth"])


@router.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = account_service.register_customer(db, payload)
    return {"message": "Account created successfully.", "user": serialize_user(user)}


@router.post("/api/auth/login")
def login(
    payload: LoginRequest,
    response: Response,
    hs_guest_cart: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    user = account_service.authenticate_user(db, payload, guest_session_id=hs_guest_cart)
    set_session_cookie(response, user, payload.portal_type)  # type: ignore[arg-type]
    return {"user": serialize_user(user), "portal_type": payload.portal_type}


@router.post("/api/auth/logout")
def logout(response: Response):
    clear_session_cookie(response)
    return {"message": "Logged out."}


@router.get("/api/auth/me")
def me(user: User | None = Depends(get_current_user_optional)):
    return {"user": serialize_user(user) if user else None}


@router.put("/api/auth/customer/shipping")
def update_customer_shipping(
    payload: CustomerShippingUpdateSchema,
    customer: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    profile = account_service.update_customer_shipping(db, customer, payload)
    return {"shipping_details": profile.get_shipping_details()}


@router.post("/api/auth/password-reset/request")
def request_password_reset(payload: PasswordResetRequestSchema, db: Session = Depends(get_db)):
    account_service.request_password_reset(db, str(payload.email))
    return {"message": "If an account with that email exists, a password reset link has been sent."}


@router.get("/api/auth/password-reset/validate")
def validate_reset_token(token: str, db: Session = Depends(get_db)):
    return {"valid": account_service.validate_reset_token(db, token)}


@router.post("/api/auth/password-reset/confirm")
def confirm_password_reset(payload: PasswordResetConfirmSchema, db: Session = Depends(get_db)):
    account_service.reset_password(db, payload)
    return {"message": "Password has been updated. You can now log in."}


@router.get("/api/admin/account")
def get_owner_profile(owner: User = Depends(require_owner)):
    return {"user": serialize_user(owner)}


@router.put("/api/admin/account/profile")
def update_owner_profile(
    payload: OwnerProfileUpdateSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    updated = account_service.update_owner_profile(db, owner, payload)
    return {"user": serialize_user(updated)}


@router.put("/api/admin/account/password")
def change_owner_password(
    payload: OwnerPasswordChangeSchema,
    owner: User = Depends(require_owner),
    db: Session = Depends(get_db),
):
    account_service.change_owner_password(db, owner, payload)
    return {"message": "Password updated successfully."}
