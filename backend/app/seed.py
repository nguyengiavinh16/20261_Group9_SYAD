from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import encrypt_secret, hash_password
from app.models.accounts import Customer, User
from app.models.catalog import Category, CustomizationOption, Product, StockRecord
from app.models.settings import NotificationSettings, ShopSettings


def _write_seed_svgs() -> dict[str, str]:
    seed_dir = Path(settings.UPLOAD_DIR) / "seed"
    seed_dir.mkdir(parents=True, exist_ok=True)
    items = [
        ("ceramic_mug.svg", "#C96A42", "#F4EAE1", "Artisan Ceramic Mug"),
        ("macrame_bag.svg", "#8D6E63", "#EFE6DC", "Woven Macrame Tote"),
        ("leather_journal.svg", "#6D4C41", "#EDE0D4", "Stitched Leather Journal"),
        ("soy_candle.svg", "#A67C52", "#F6EFE7", "Botanical Soy Candle"),
        ("linen_apron.svg", "#5D7052", "#EBF0E6", "Linen Studio Apron"),
        ("wooden_tray.svg", "#9C6644", "#F2E8DE", "Carved Acacia Tray"),
    ]
    paths: dict[str, str] = {}
    for filename, accent, bg, title in items:
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480" viewBox="0 0 640 480">
  <rect width="640" height="480" fill="{bg}"/>
  <circle cx="320" cy="210" r="115" fill="{accent}" opacity="0.16"/>
  <rect x="235" y="135" width="170" height="150" rx="22" fill="{accent}" opacity="0.88"/>
  <rect x="255" y="155" width="130" height="110" rx="14" fill="#FFFFFF" opacity="0.24"/>
  <text x="320" y="348" text-anchor="middle" font-family="Georgia, serif" font-size="24" fill="#3E2723">{title}</text>
  <text x="320" y="380" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#6D4C41">Mộc Nhiên Handmade Craft</text>
</svg>"""
        (seed_dir / filename).write_text(svg, encoding="utf-8")
        paths[filename] = f"/uploads/seed/{filename}"
    return paths


def seed_initial_data(db: Session) -> None:
    svg_paths = _write_seed_svgs()

    if not db.get(ShopSettings, 1):
        db.add(
            ShopSettings(
                setting_id=1,
                shop_name="Mộc Nhiên Handmade",
                shop_address="Số 15 Ngõ 42 Tràng Tiền, Hoàn Kiếm, Hà Nội",
                shop_phone="0912345678",
                shop_email="hello@mocnhien.vn",
                payment_provider="manual",
                bank_transfer_enabled=True,
                cod_enabled=True,
                bank_name="Vietcombank",
                bank_account_number="0011009988776",
                bank_account_holder="NGUYEN THI MOC NHIEN",
                payment_time_limit_hours=24,
                shipping_provider="manual",
                shipping_fee=30000,
                low_stock_threshold=5,
                review_moderation="manual",
                privacy_policy=(
                    "Pursuant to Vietnam's Decree No. 13/2023/ND-CP on Personal Data Protection, "
                    "Mộc Nhiên Handmade collects only the name, phone number, email, and delivery address "
                    "required to process orders, provide order tracking, and send status notifications."
                ),
                return_policy=(
                    "Handmade items may be exchanged or returned within 7 days of delivery if damaged "
                    "during transit or if customization does not match your order confirmation."
                ),
            )
        )

    if not db.get(NotificationSettings, 1):
        db.add(
            NotificationSettings(
                setting_id=1,
                provider="console",
                credentials=encrypt_secret("dev-console-key"),
                sender_name="Mộc Nhiên Handmade",
                sender_email="noreply@mocnhien.vn",
            )
        )

    owner_exists = db.scalar(select(User).where(User.role == "owner"))
    if not owner_exists:
        db.add(
            User(
                full_name="Nguyễn Mộc Nhiên",
                email="owner@mocnhien.vn",
                phone="0912345678",
                password_hash=hash_password("Admin@123456"),
                role="owner",
            )
        )

    customer_exists = db.scalar(select(User).where(User.email == "customer@example.com"))
    if not customer_exists:
        c_user = User(
            full_name="Trần Minh Anh",
            email="customer@example.com",
            phone="0987654321",
            password_hash=hash_password("Customer@123456"),
            role="customer",
        )
        db.add(c_user)
        db.flush()
        db.add(
            Customer(
                user_id=c_user.user_id,
                address_line="28 Nguyễn Chí Thanh",
                ward="Láng Thượng",
                province="Hà Nội",
            )
        )

    product_count = db.scalar(select(func.count(Product.product_id))) or 0
    if product_count == 0:
        categories = {
            "Gốm sứ": Category(name="Gốm sứ", description="Sản phẩm gốm nung thủ công"),
            "Túi & Vải": Category(name="Túi & Vải", description="Túi macrame và tạp dề linen"),
            "Da & Sổ tay": Category(name="Da & Sổ tay", description="Sổ da khâu tay"),
            "Nến & Gỗ": Category(name="Nến & Gỗ", description="Nến thơm sáp đậu nành và khay gỗ"),
        }
        db.add_all(categories.values())
        db.flush()

        products_seed = [
            {
                "category": categories["Gốm sứ"],
                "name": "Cốc Gốm Men Tro Mộc",
                "description": "Cốc gốm vuốt tay phủ men tro tự nhiên, giữ nhiệt tốt, phù hợp pha cà phê hoặc trà.",
                "price": 185000,
                "images": [svg_paths["ceramic_mug.svg"]],
                "lead_time_days": 3,
                "stock": 14,
                "options": [
                    {"name": "Dung tích", "type": "choice", "allowed_values": ["250ml", "350ml"], "surcharge": 25000, "is_required": True},
                    {"name": "Khắc tên đáy cốc", "type": "text", "max_length": 18, "surcharge": 15000, "is_required": False},
                ],
            },
            {
                "category": categories["Túi & Vải"],
                "name": "Túi Tote Đan Macrame",
                "description": "Túi đan thủ công từ sợi cotton xoắn mềm mại, chắc chắn, thích hợp đi chơi hoặc đi biển.",
                "price": 320000,
                "images": [svg_paths["macrame_bag.svg"]],
                "lead_time_days": 4,
                "stock": 8,
                "options": [
                    {"name": "Màu sợi", "type": "choice", "allowed_values": ["Kem mộc", "Nâu đất", "Xanh rêu"], "surcharge": 0, "is_required": True},
                    {"name": "Thẻ lời chúc", "type": "text", "max_length": 60, "surcharge": 10000, "is_required": False},
                ],
            },
            {
                "category": categories["Da & Sổ tay"],
                "name": "Sổ Tay Da Bò Khâu Tay",
                "description": "Bìa da bò thật khâu tay mũi yên ngựa, giấy kraft định lượng 100gsm không lem mực.",
                "price": 450000,
                "images": [svg_paths["leather_journal.svg"]],
                "lead_time_days": 5,
                "stock": 10,
                "options": [
                    {"name": "Màu da", "type": "choice", "allowed_values": ["Nâu bò", "Đen cổ điển"], "surcharge": 0, "is_required": True},
                    {"name": "Dập chữ tên riêng", "type": "text", "max_length": 15, "surcharge": 30000, "is_required": False},
                ],
            },
            {
                "category": categories["Nến & Gỗ"],
                "name": "Nến Thơm Sáp Đậu Nành Thảo Mộc",
                "description": "Đổ tay hoàn toàn từ sáp đậu nành thiên nhiên, bấc gỗ lách tách và tinh dầu sả chanh - gỗ tuyết tùng.",
                "price": 210000,
                "images": [svg_paths["soy_candle.svg"]],
                "lead_time_days": 2,
                "stock": 3,
                "options": [
                    {"name": "Mùi hương", "type": "choice", "allowed_values": ["Sả chanh & Tuyết tùng", "Hoa nhài & Trà trắng"], "surcharge": 0, "is_required": True},
                ],
            },
            {
                "category": categories["Túi & Vải"],
                "name": "Tạp Dề Linen Làm Vườn",
                "description": "Vải linen tưng dày dặn, dây đeo chéo vai giảm mỏi cổ, có túi lớn phía trước.",
                "price": 275000,
                "images": [svg_paths["linen_apron.svg"]],
                "lead_time_days": 3,
                "stock": 12,
                "options": [
                    {"name": "Kích cỡ", "type": "choice", "allowed_values": ["M", "L"], "surcharge": 0, "is_required": True},
                    {"name": "Thêu tên ngực áo", "type": "text", "max_length": 20, "surcharge": 25000, "is_required": False},
                ],
            },
            {
                "category": categories["Nến & Gỗ"],
                "name": "Khay Gỗ Tràm Đẽo Tay",
                "description": "Gỗ tràm tự nhiên nguyên khối, xử lý dầu lanh an toàn thực phẩm.",
                "price": 240000,
                "images": [svg_paths["wooden_tray.svg"]],
                "lead_time_days": 4,
                "stock": 0,
                "options": [],
            },
        ]

        for entry in products_seed:
            p = Product(
                category_id=entry["category"].category_id,
                name=entry["name"],
                description=entry["description"],
                price=entry["price"],
                images=entry["images"],
                lead_time_days=entry["lead_time_days"],
                stock=entry["stock"],
                reserved_quantity=0,
                is_published=True,
            )
            db.add(p)
            db.flush()
            db.add(
                StockRecord(
                    product_id=p.product_id,
                    change=entry["stock"],
                    stock_after=entry["stock"],
                    reason="Initial stock",
                )
            )
            for opt in entry["options"]:
                db.add(
                    CustomizationOption(
                        product_id=p.product_id,
                        name=opt["name"],
                        type=opt["type"],
                        allowed_values=opt.get("allowed_values"),
                        max_length=opt.get("max_length"),
                        surcharge=opt.get("surcharge", 0),
                        is_required=opt.get("is_required", False),
                    )
                )

    db.commit()
