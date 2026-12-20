import io
from pathlib import Path
from PIL import Image
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.seed import seed_initial_data


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_shop.db"
    test_engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})

    @event.listens_for(test_engine, "connect")
    def _fk(dbapi_conn, _):
        c = dbapi_conn.cursor()
        c.execute("PRAGMA foreign_keys=ON;")
        c.close()

    TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=test_engine)
    with TestingSessionLocal() as db:
        seed_initial_data(db)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()
    test_engine.dispose()


def _login_owner(client: TestClient):
    res = client.post(
        "/api/auth/login",
        json={"email": "owner@mocnhien.vn", "password": "Admin@123456", "portal_type": "admin"},
    )
    assert res.status_code == 200, res.text


def _login_customer(client: TestClient, email: str = "customer@example.com", password: str = "Customer@123456"):
    res = client.post(
        "/api/auth/login",
        json={"email": email, "password": password, "portal_type": "storefront"},
    )
    assert res.status_code == 200, res.text


def test_catalog_browse_and_portal_separation(client: TestClient):
    assert client.get("/api/health").json()["status"] == "ok"
    cat_resp = client.get("/api/catalog/products?page=1")
    assert cat_resp.status_code == 200
    assert cat_resp.json()["total_items"] == 6

    # Customer cannot login on admin portal; owner cannot login on storefront portal
    r1 = client.post(
        "/api/auth/login",
        json={"email": "customer@example.com", "password": "Customer@123456", "portal_type": "admin"},
    )
    assert r1.status_code == 401
    r2 = client.post(
        "/api/auth/login",
        json={"email": "owner@mocnhien.vn", "password": "Admin@123456", "portal_type": "storefront"},
    )
    assert r2.status_code == 401


def test_mass_assignment_rejected_at_controller_boundary(client: TestClient):
    _login_owner(client)
    # Issue #4 fix: extra stock field rejected in editProduct
    resp = client.put(
        "/api/admin/products/1",
        json={
            "name": "Hacked Mug",
            "description": "desc",
            "images": [],
            "price": 100000,
            "category_id": 1,
            "lead_time_days": 2,
            "stock": 9999,
        },
    )
    assert resp.status_code == 422

    # Issue #4 fix: extra total/status field rejected in placeOrder
    order_resp = client.post(
        "/api/orders",
        json={
            "recipient_name": "Tester",
            "phone": "0912345678",
            "email": "tester@example.com",
            "shipping_address": "123 Le Loi, Ha Noi",
            "payment_method": "cod",
            "total": 1,
        },
    )
    assert order_resp.status_code == 422


def test_full_order_lifecycle_stock_reservation_and_reviews(client: TestClient):
    _login_customer(client)

    # Product 4 (Soy Candle) has stock=3. Add qty=5 -> capped at 3 with notice.
    add_res = client.post(
        "/api/cart/items",
        json={"product_id": 4, "quantity": 5, "selected_options": [{"option_id": 7, "value": "Lemongrass & Cedarwood"}]},
    )
    assert add_res.status_code == 200
    assert add_res.json()["cart"]["items"][0]["quantity"] == 3
    assert add_res.json()["notice"] is not None

    # Place order (bank_transfer) -> reserves all 3 units
    place_res = client.post(
        "/api/orders",
        json={
            "recipient_name": "Tran Minh Anh",
            "phone": "0987654321",
            "email": "customer@example.com",
            "shipping_address": "28 Nguyen Chi Thanh St., Hanoi",
            "payment_method": "bank_transfer",
        },
    )
    assert place_res.status_code == 201, place_res.text
    order = place_res.json()["order"]
    order_id = order["order_id"]
    order_item_id = order["items"][0]["order_item_id"]
    assert order["status"] == "Pending Confirmation"
    assert order["payment"]["status"] == "Awaiting Payment"

    # Product 4 now has 0 available stock
    prod4 = client.get("/api/catalog/products/4").json()["product"]
    assert prod4["available_stock"] == 0
    assert prod4["is_in_stock"] is False

    # Guest track order works with order_code + email
    track_res = client.get(f"/api/orders/track?order_code={order['order_code']}&email=customer@example.com")
    assert track_res.status_code == 200

    # Customer order details endpoint (Issue #7 fix)
    my_detail = client.get(f"/api/my-orders/{order_id}")
    assert my_detail.status_code == 200

    # Switch to owner and fulfill the order
    _login_owner(client)
    assert client.get(f"/api/admin/orders/{order_id}").status_code == 200
    assert client.post(f"/api/admin/orders/{order_id}/confirm").status_code == 200
    # Cannot start preparation before bank transfer is Paid
    assert client.post(f"/api/admin/orders/{order_id}/start-preparation").status_code == 400
    assert client.post(f"/api/admin/orders/{order_id}/mark-paid").status_code == 200
    assert client.post(f"/api/admin/orders/{order_id}/start-preparation").status_code == 200
    ship_res = client.post(
        f"/api/admin/orders/{order_id}/ship",
        json={"carrier": "GHN", "tracking_code": "GHN123456"},
    )
    assert ship_res.status_code == 200
    assert ship_res.json()["order"]["status"] == "Shipped"

    # Physical stock & reserved_quantity should both be 0 now
    stock_detail = client.get("/api/admin/stock/4").json()
    assert stock_detail["product"]["stock"] == 0
    assert stock_detail["product"]["reserved_quantity"] == 0
    assert stock_detail["history"][0]["change"] == -3

    assert client.post(f"/api/admin/orders/{order_id}/complete").status_code == 200

    # Customer submits review (Issue #7 getReviewFormData + submitOrEditReview)
    _login_customer(client)
    assert client.get(f"/api/reviews/form/{order_item_id}").status_code == 200
    rev_res = client.post(f"/api/reviews/{order_item_id}", json={"rating": 5, "comment": "Smells wonderful and looks great!"})
    assert rev_res.status_code == 200
    review_id = rev_res.json()["review"]["review_id"]
    assert rev_res.json()["review"]["status"] == "Pending"

    # Owner opens review details (Issue #7 getReviewDetails), approves, and replies
    _login_owner(client)
    assert client.get(f"/api/admin/reviews/{review_id}").status_code == 200
    assert client.post(f"/api/admin/reviews/{review_id}/moderate", json={"action": "approve"}).status_code == 200
    reply_res = client.post(f"/api/admin/reviews/{review_id}/reply", json={"reply_text": "Thank you for supporting our shop!"})
    assert reply_res.status_code == 200
    assert reply_res.json()["review"]["status"] == "Published"

    # Sales report reflects completed order
    report = client.get("/api/admin/reports/sales").json()
    assert report["order_count"] == 1
    assert report["revenue"] == order["total"]

    # Deleting a product with existing orders hides it instead of deleting
    del_res = client.delete("/api/admin/products/4")
    assert del_res.status_code == 200
    assert del_res.json()["outcome"] == "hidden"


def test_settings_and_image_upload_and_owner_account(client: TestClient):
    _login_owner(client)

    # Stock list (Issue #7 fix)
    stock_list = client.get("/api/admin/stock")
    assert stock_list.status_code == 200
    assert len(stock_list.json()["products"]) == 6

    # Upload real PNG image (Issue #7 fix)
    buf = io.BytesIO()
    Image.new("RGB", (60, 60), color=(180, 100, 60)).save(buf, format="PNG")
    buf.seek(0)
    up_res = client.post("/api/admin/products/upload-image", files={"file": ("sample.png", buf, "image/png")})
    assert up_res.status_code == 200
    assert up_res.json()["image_path"].startswith("/uploads/")

    # Shop settings (Issue #3 fix: payment_provider + shipping_provider saved together with bank & shipping fee)
    shop_get = client.get("/api/admin/settings/shop").json()["settings"]
    shop_get.pop("enabled_payment_methods")
    shop_get["shipping_provider"] = "ghn_api"
    shop_get["shipping_fee"] = 35000
    assert client.put("/api/admin/settings/shop", json=shop_get).status_code == 200

    # Validation: disabling both payment methods fails
    bad_shop = dict(shop_get, bank_transfer_enabled=False, cod_enabled=False)
    assert client.put("/api/admin/settings/shop", json=bad_shop).status_code == 400

    # Notification settings (A2): test email rejected when INVALID -> settings NOT overwritten
    bad_notif = client.put(
        "/api/admin/settings/notifications",
        json={
            "provider": "console",
            "credentials": "INVALID",
            "sender_name": "Bad",
            "sender_email": "bad@mocnhien.vn",
        },
    )
    assert bad_notif.status_code == 400
    assert client.get("/api/admin/settings/notifications").json()["settings"]["sender_email"] == "noreply@mocnhien.vn"

    ok_notif = client.put(
        "/api/admin/settings/notifications",
        json={
            "provider": "console",
            "credentials": "valid-api-key-123",
            "sender_name": "Moc Nhien Store",
            "sender_email": "shop@mocnhien.vn",
        },
    )
    assert ok_notif.status_code == 200
    assert ok_notif.json()["settings"]["sender_email"] == "shop@mocnhien.vn"

    # Owner profile & password change (A3)
    assert (
        client.put(
            "/api/admin/account/profile",
            json={"full_name": "Nguyen Moc Nhien", "email": "owner@mocnhien.vn", "phone": "0912345679"},
        ).status_code
        == 200
    )
    assert (
        client.put(
            "/api/admin/account/password",
            json={
                "current_password": "Admin@123456",
                "new_password": "NewAdmin@123456",
                "confirm_new_password": "NewAdmin@123456",
            },
        ).status_code
        == 200
    )
