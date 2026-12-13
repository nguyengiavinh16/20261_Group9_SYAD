from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.catalog import Category
from app.serializers import (
    serialize_category,
    serialize_option,
    serialize_product,
    serialize_review,
    serialize_shop_settings,
)
from app.services import catalog_service
from app.services.notification_service import get_shop_settings

router = APIRouter(prefix="/api/catalog", tags=["Storefront Catalog"])


@router.get("/shop-info")
def get_public_shop_info(db: Session = Depends(get_db)):
    shop = get_shop_settings(db)
    data = serialize_shop_settings(shop)
    return {
        "shop_name": data["shop_name"],
        "shop_address": data["shop_address"],
        "shop_phone": data["shop_phone"],
        "shop_email": data["shop_email"],
        "enabled_payment_methods": data["enabled_payment_methods"],
        "shipping_fee": data["shipping_fee"],
        "privacy_policy": data["privacy_policy"],
        "return_policy": data["return_policy"],
    }


@router.get("/categories")
def list_categories(db: Session = Depends(get_db)):
    cats = db.scalars(select(Category).order_by(Category.name.asc())).all()
    return {"categories": [serialize_category(c) for c in cats]}


@router.get("/products")
def browse_products(
    keyword: str | None = Query(default=None),
    category_id: int | None = Query(default=None),
    in_stock_only: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    db: Session = Depends(get_db),
):
    res = catalog_service.browse_or_search_catalog(
        db,
        keyword=keyword,
        category_id=category_id,
        in_stock_only=in_stock_only,
        page=page,
    )
    return {
        "products": [serialize_product(p) for p in res["products"]],
        "categories": [serialize_category(c) for c in res["categories"]],
        "current_page": res["current_page"],
        "total_pages": res["total_pages"],
        "total_items": res["total_items"],
    }


@router.get("/products/{product_id}")
def product_details(product_id: int, db: Session = Depends(get_db)):
    res = catalog_service.get_product_details(db, product_id)
    return {
        "product": serialize_product(res["product"]),
        "options": [serialize_option(o) for o in res["options"]],
        "reviews": [serialize_review(r) for r in res["reviews"]],
        "average_rating": res["average_rating"],
    }
