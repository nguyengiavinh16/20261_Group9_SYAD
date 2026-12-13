from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user_optional, get_or_create_guest_session_id
from app.models.accounts import User
from app.schemas.orders import AddCartItemSchema, UpdateCartItemQtySchema, ValidateCustomizationSchema
from app.serializers import serialize_cart
from app.services import cart_service

router = APIRouter(prefix="/api/cart", tags=["Shopping Cart"])


@router.get("")
def get_cart(
    response: Response,
    user: User | None = Depends(get_current_user_optional),
    guest_session_id: str = Depends(get_or_create_guest_session_id),
    db: Session = Depends(get_db),
):
    cart = cart_service.get_or_create_cart(db, user, guest_session_id)
    return {"cart": serialize_cart(cart)}


@router.post("/validate-customization")
def validate_customization(payload: ValidateCustomizationSchema, db: Session = Depends(get_db)):
    res = cart_service.validate_customization(db, payload.product_id, payload.selected_options)
    return {
        "valid": res["valid"],
        "unit_price": res["unit_price"],
        "surcharge_total": res["surcharge_total"],
    }


@router.post("/items")
def add_item(
    payload: AddCartItemSchema,
    response: Response,
    user: User | None = Depends(get_current_user_optional),
    guest_session_id: str = Depends(get_or_create_guest_session_id),
    db: Session = Depends(get_db),
):
    cart, notice = cart_service.add_item_to_cart(db, user, guest_session_id, payload)
    return {"cart": serialize_cart(cart), "notice": notice}


@router.put("/items/{cart_item_id}")
def update_item(
    cart_item_id: int,
    payload: UpdateCartItemQtySchema,
    response: Response,
    user: User | None = Depends(get_current_user_optional),
    guest_session_id: str = Depends(get_or_create_guest_session_id),
    db: Session = Depends(get_db),
):
    cart, notice = cart_service.update_cart_item_quantity(db, user, guest_session_id, cart_item_id, payload)
    return {"cart": serialize_cart(cart), "notice": notice}


@router.delete("/items/{cart_item_id}")
def remove_item(
    cart_item_id: int,
    response: Response,
    user: User | None = Depends(get_current_user_optional),
    guest_session_id: str = Depends(get_or_create_guest_session_id),
    db: Session = Depends(get_db),
):
    cart = cart_service.remove_cart_item(db, user, guest_session_id, cart_item_id)
    return {"cart": serialize_cart(cart)}
