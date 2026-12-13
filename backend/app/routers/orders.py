from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user_optional, get_or_create_guest_session_id, require_customer
from app.models.accounts import User
from app.schemas.orders import PlaceOrderSchema
from app.serializers import serialize_order_detail, serialize_order_summary
from app.services import order_service

router = APIRouter(tags=["Customer Orders"])


@router.post("/api/orders", status_code=status.HTTP_201_CREATED)
def place_order(
    payload: PlaceOrderSchema,
    user: User | None = Depends(get_current_user_optional),
    guest_session_id: str = Depends(get_or_create_guest_session_id),
    db: Session = Depends(get_db),
):
    order, instructions = order_service.place_order(db, user, guest_session_id, payload)
    return {
        "order": serialize_order_detail(order),
        "payment_instructions": instructions,
    }


@router.get("/api/orders/track")
def track_order(
    order_code: str = Query(min_length=3),
    email: str = Query(min_length=3),
    db: Session = Depends(get_db),
):
    order = order_service.track_order(db, order_code, email)
    return {"order": serialize_order_detail(order)}


@router.get("/api/my-orders")
def get_my_orders(
    customer: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    orders = order_service.get_customer_orders(db, customer.user_id)
    return {"orders": [serialize_order_summary(o) for o in orders]}


@router.get("/api/my-orders/{order_id}")
def get_my_order_detail(
    order_id: int,
    customer: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    res = order_service.get_customer_order_details(db, customer.user_id, order_id)
    return {
        "order": serialize_order_detail(res["order"]),
        "review_actions": res["review_actions"],
    }
