import io
import math
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from PIL import Image
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models.accounts import Customer
from app.models.catalog import Category, CustomizationOption, Product, StockRecord
from app.models.orders import OrderItem
from app.models.reviews import Review
from app.schemas.catalog import (
    CustomizationOptionSaveSchema,
    ProductCreateSchema,
    ProductMetadataUpdateSchema,
    StockAdjustSchema,
)
from app.services.notification_service import get_shop_settings

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


def browse_or_search_catalog(
    db: Session,
    keyword: str | None = None,
    category_id: int | None = None,
    in_stock_only: bool = False,
    page: int = 1,
    page_size: int | None = None,
) -> dict:
    size = page_size or settings.DEFAULT_PAGE_SIZE
    page = max(1, page)

    stmt = (
        select(Product)
        .join(Category)
        .options(selectinload(Product.category))
        .where(Product.is_published.is_(True))
    )
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)
    if in_stock_only:
        stmt = stmt.where((Product.stock - Product.reserved_quantity) > 0)
    if keyword and keyword.strip():
        pattern = f"%{keyword.strip()}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(pattern),
                Product.description.ilike(pattern),
                Category.name.ilike(pattern),
            )
        )

    stmt = stmt.order_by(Product.created_at.desc(), Product.product_id.desc())
    all_matching = db.scalars(stmt).all()
    total_items = len(all_matching)
    total_pages = max(1, math.ceil(total_items / size))
    offset = (page - 1) * size
    items = all_matching[offset : offset + size]
    categories = db.scalars(select(Category).order_by(Category.name.asc())).all()

    return {
        "products": items,
        "categories": categories,
        "current_page": page,
        "total_pages": total_pages,
        "total_items": total_items,
    }


def get_product_details(db: Session, product_id: int) -> dict:
    product = db.scalar(
        select(Product)
        .options(selectinload(Product.category), selectinload(Product.customization_options))
        .where(Product.product_id == product_id, Product.is_published.is_(True))
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")

    reviews = db.scalars(
        select(Review)
        .options(selectinload(Review.customer).selectinload(Customer.user))
        .where(Review.product_id == product_id, Review.status == "Published")
        .order_by(Review.created_at.desc())
    ).all()
    avg_rating = round(sum(r.rating for r in reviews) / len(reviews), 1) if reviews else 0.0

    return {
        "product": product,
        "options": product.customization_options,
        "reviews": reviews,
        "average_rating": avg_rating,
    }


def list_all_products(db: Session) -> list[Product]:
    return list(
        db.scalars(
            select(Product)
            .options(selectinload(Product.category))
            .order_by(Product.created_at.desc(), Product.product_id.desc())
        ).all()
    )


def get_product_for_edit(db: Session, product_id: int) -> dict:
    product = db.scalar(
        select(Product).options(selectinload(Product.category)).where(Product.product_id == product_id)
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    categories = db.scalars(select(Category).order_by(Category.name.asc())).all()
    return {"product": product, "categories": categories}


async def upload_product_image(file: UploadFile) -> str:
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image extension. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}",
        )
    content = await file.read()
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Image size exceeds 5 MB limit.")

    try:
        with Image.open(io.BytesIO(content)) as img:
            img.verify()
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or corrupted image file.") from exc

    target_name = f"{uuid4().hex}{ext}"
    target_path = Path(settings.UPLOAD_DIR) / target_name
    target_path.write_bytes(content)
    return f"/uploads/{target_name}"


def create_product(db: Session, payload: ProductCreateSchema) -> Product:
    if not db.get(Category, payload.category_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category does not exist.")

    product = Product(
        name=payload.name,
        description=payload.description,
        images=payload.images,
        price=payload.price,
        category_id=payload.category_id,
        lead_time_days=payload.lead_time_days,
        stock=payload.initial_stock,
        reserved_quantity=0,
        is_published=payload.is_published,
    )
    db.add(product)
    db.flush()
    db.add(
        StockRecord(
            product_id=product.product_id,
            change=payload.initial_stock,
            stock_after=payload.initial_stock,
            reason="Initial stock",
        )
    )
    db.commit()
    db.refresh(product)
    return product


def edit_product_metadata(db: Session, product_id: int, payload: ProductMetadataUpdateSchema) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    if not db.get(Category, payload.category_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category does not exist.")

    product.name = payload.name
    product.description = payload.description
    product.images = payload.images
    product.price = payload.price
    product.category_id = payload.category_id
    product.lead_time_days = payload.lead_time_days
    db.commit()
    db.refresh(product)
    return product


def toggle_product_visibility(db: Session, product_id: int, is_published: bool) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    product.is_published = is_published
    db.commit()
    db.refresh(product)
    return product


def delete_or_hide_product(db: Session, product_id: int) -> str:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    has_orders = db.scalar(select(func.count(OrderItem.order_item_id)).where(OrderItem.product_id == product_id))
    if has_orders and has_orders > 0:
        product.is_published = False
        db.commit()
        return "hidden"
    db.delete(product)
    db.commit()
    return "deleted"


def get_customization_options(db: Session, product_id: int) -> dict:
    product = db.scalar(
        select(Product).options(selectinload(Product.customization_options)).where(Product.product_id == product_id)
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    return {"product": product, "options": product.customization_options}


def save_customization_option(db: Session, product_id: int, payload: CustomizationOptionSaveSchema) -> CustomizationOption:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    if payload.type == "choice" and (not payload.allowed_values or len(payload.allowed_values) == 0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Choice option must include at least one allowed value.",
        )

    if payload.option_id:
        option = db.scalar(
            select(CustomizationOption).where(
                CustomizationOption.option_id == payload.option_id,
                CustomizationOption.product_id == product_id,
            )
        )
        if not option:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customization option not found.")
    else:
        option = CustomizationOption(product_id=product_id)
        db.add(option)

    option.name = payload.name
    option.type = payload.type
    option.allowed_values = payload.allowed_values if payload.type == "choice" else None
    option.max_length = payload.max_length if payload.type == "text" else None
    option.surcharge = payload.surcharge
    option.is_required = payload.is_required
    db.commit()
    db.refresh(option)
    return option


def delete_customization_option(db: Session, option_id: int) -> None:
    option = db.get(CustomizationOption, option_id)
    if not option:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customization option not found.")
    db.delete(option)
    db.commit()


def get_stock_list(db: Session) -> dict:
    shop = get_shop_settings(db)
    products = list_all_products(db)
    last_changes: dict[int, str] = {}
    for p in products:
        latest = db.scalar(
            select(StockRecord.created_at)
            .where(StockRecord.product_id == p.product_id)
            .order_by(StockRecord.created_at.desc(), StockRecord.record_id.desc())
            .limit(1)
        )
        if latest:
            last_changes[p.product_id] = latest.isoformat()
    return {
        "products": products,
        "low_stock_threshold": shop.low_stock_threshold,
        "last_changes": last_changes,
    }


def get_stock_details(db: Session, product_id: int) -> dict:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    history = db.scalars(
        select(StockRecord)
        .where(StockRecord.product_id == product_id)
        .order_by(StockRecord.created_at.desc(), StockRecord.record_id.desc())
        .execution_options(populate_existing=True)
    ).all()
    return {"product": product, "history": history}


def adjust_stock(db: Session, product_id: int, payload: StockAdjustSchema) -> dict:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    if payload.new_stock < product.reserved_quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"New stock ({payload.new_stock}) cannot be less than reserved quantity ({product.reserved_quantity}).",
        )
    delta = payload.new_stock - product.stock
    product.stock = payload.new_stock
    db.add(
        StockRecord(
            product_id=product_id,
            change=delta,
            stock_after=payload.new_stock,
            reason=payload.reason.strip() or "Manual adjustment",
        )
    )
    db.commit()
    return get_stock_details(db, product_id)


def get_low_stock_products(db: Session) -> list[Product]:
    shop = get_shop_settings(db)
    return list(
        db.scalars(
            select(Product)
            .where((Product.stock - Product.reserved_quantity) < shop.low_stock_threshold)
            .order_by((Product.stock - Product.reserved_quantity).asc())
        ).all()
    )
