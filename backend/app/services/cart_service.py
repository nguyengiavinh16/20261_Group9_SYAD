from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.accounts import User, utcnow
from app.models.cart import Cart, CartItem
from app.models.catalog import CustomizationOption, Product
from app.models.orders import SelectedOption
from app.schemas.orders import AddCartItemSchema, SelectedOptionInput, UpdateCartItemQtySchema


def _load_cart_with_items(db: Session, cart_id: int) -> Cart:
    cart = db.scalar(
        select(Cart)
        .options(
            selectinload(Cart.items).selectinload(CartItem.product),
            selectinload(Cart.items).selectinload(CartItem.selected_options),
        )
        .where(Cart.cart_id == cart_id)
        .execution_options(populate_existing=True)
    )
    assert cart is not None
    return cart


def get_or_create_cart(db: Session, user: User | None, guest_session_id: str | None) -> Cart:
    if user and user.role == "customer":
        cart = db.scalar(select(Cart).where(Cart.customer_id == user.user_id))
        if not cart:
            cart = Cart(customer_id=user.user_id)
            db.add(cart)
            db.commit()
        return _load_cart_with_items(db, cart.cart_id)

    if not guest_session_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing guest session.")
    cart = db.scalar(select(Cart).where(Cart.session_id == guest_session_id))
    if not cart:
        cart = Cart(session_id=guest_session_id)
        db.add(cart)
        db.commit()
    return _load_cart_with_items(db, cart.cart_id)


def validate_customization(
    db: Session, product_id: int, selected_inputs: list[SelectedOptionInput]
) -> dict:
    product = db.scalar(
        select(Product).options(selectinload(Product.customization_options)).where(Product.product_id == product_id)
    )
    if not product or not product.is_published:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")

    by_id: dict[int, CustomizationOption] = {opt.option_id: opt for opt in product.customization_options}
    provided_map: dict[int, str] = {item.option_id: item.value.strip() for item in selected_inputs}

    errors: list[str] = []
    resolved: list[tuple[CustomizationOption, str]] = []
    surcharge_total = 0

    for opt in product.customization_options:
        val = provided_map.get(opt.option_id, "")
        ok, err = opt.validate_value(val)
        if not ok and err:
            errors.append(err)
        elif val:
            resolved.append((opt, val))
            surcharge_total += opt.surcharge

    for opt_id in provided_map:
        if opt_id not in by_id:
            errors.append(f"Option {opt_id} does not belong to this product.")

    if errors:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=errors)

    return {
        "valid": True,
        "unit_price": product.price + surcharge_total,
        "surcharge_total": surcharge_total,
        "resolved": resolved,
    }


def add_item_to_cart(
    db: Session,
    user: User | None,
    guest_session_id: str | None,
    payload: AddCartItemSchema,
) -> tuple[Cart, str | None]:
    product = db.get(Product, payload.product_id)
    if not product or not product.is_published:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    if product.available_stock <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is out of stock.")

    validation = validate_customization(db, payload.product_id, payload.selected_options)
    cart = get_or_create_cart(db, user, guest_session_id)

    chosen_signature = sorted((opt.option_id, val) for opt, val in validation["resolved"])
    existing_match: CartItem | None = None
    for item in cart.items:
        if item.product_id == payload.product_id:
            item_sig = sorted((o.option_id, o.value) for o in item.selected_options)
            if item_sig == chosen_signature:
                existing_match = item
                break

    notice: str | None = None
    avail = product.available_stock
    if existing_match:
        desired = existing_match.quantity + payload.quantity
        if desired > avail:
            existing_match.quantity = avail
            notice = f"Quantity for '{product.name}' was limited to available stock ({avail})."
        else:
            existing_match.quantity = desired
    else:
        qty = payload.quantity
        if qty > avail:
            qty = avail
            notice = f"Quantity for '{product.name}' was limited to available stock ({avail})."
        new_item = CartItem(cart_id=cart.cart_id, product_id=product.product_id, quantity=qty)
        db.add(new_item)
        db.flush()
        for opt, val in validation["resolved"]:
            db.add(
                SelectedOption(
                    option_id=opt.option_id,
                    cart_item_id=new_item.cart_item_id,
                    option_name=opt.name,
                    value=val,
                    surcharge=opt.surcharge,
                )
            )

    cart.updated_at = utcnow()
    db.commit()
    return _load_cart_with_items(db, cart.cart_id), notice


def update_cart_item_quantity(
    db: Session,
    user: User | None,
    guest_session_id: str | None,
    cart_item_id: int,
    payload: UpdateCartItemQtySchema,
) -> tuple[Cart, str | None]:
    cart = get_or_create_cart(db, user, guest_session_id)
    target = next((item for item in cart.items if item.cart_item_id == cart_item_id), None)
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")

    avail = target.product.available_stock
    if avail <= 0:
        db.delete(target)
        db.commit()
        return _load_cart_with_items(db, cart.cart_id), f"'{target.product.name}' is now out of stock and was removed."

    notice: str | None = None
    if payload.quantity > avail:
        target.quantity = avail
        notice = f"Quantity for '{target.product.name}' was limited to available stock ({avail})."
    else:
        target.quantity = payload.quantity
    cart.updated_at = utcnow()
    db.commit()
    return _load_cart_with_items(db, cart.cart_id), notice


def remove_cart_item(
    db: Session,
    user: User | None,
    guest_session_id: str | None,
    cart_item_id: int,
) -> Cart:
    cart = get_or_create_cart(db, user, guest_session_id)
    target = next((item for item in cart.items if item.cart_item_id == cart_item_id), None)
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")
    db.delete(target)
    cart.updated_at = utcnow()
    db.commit()
    return _load_cart_with_items(db, cart.cart_id)
