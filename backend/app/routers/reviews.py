from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_customer
from app.models.accounts import User
from app.schemas.settings import ReviewSubmitSchema
from app.serializers import serialize_product, serialize_review
from app.services import review_report_service

router = APIRouter(prefix="/api/reviews", tags=["Customer Reviews"])


@router.get("/form/{order_item_id}")
def get_review_form_data(
    order_item_id: int,
    customer: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    res = review_report_service.get_review_form_data(db, customer, order_item_id)
    item = res["order_item"]
    return {
        "order_item": {
            "order_item_id": item.order_item_id,
            "product_name": item.product_name,
            "unit_price": item.unit_price,
            "quantity": item.quantity,
        },
        "order_code": res["order_code"],
        "product": serialize_product(res["product"]),
        "existing_review": serialize_review(res["existing_review"]) if res["existing_review"] else None,
    }


@router.post("/{order_item_id}")
def submit_or_edit_review(
    order_item_id: int,
    payload: ReviewSubmitSchema,
    customer: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    review = review_report_service.submit_or_edit_review(db, customer, order_item_id, payload)
    loaded = review_report_service.get_review_details(db, review.review_id)
    return {"review": serialize_review(loaded)}
