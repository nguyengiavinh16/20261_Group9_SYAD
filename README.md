# Handmade Shop Online Store & Management System

Hệ thống bán hàng và quản lý cửa hàng đồ thủ công (**Mộc Nhiên Handmade**), được triển khai bám sát tài liệu phân tích & thiết kế đã hiệu chỉnh trong [`report/`](report/):

- **Backend:** Python + FastAPI + SQLAlchemy 2.0 + Pydantic v2 (`ConfigDict(extra="forbid")` chống mass-assignment ở toàn bộ tầng Controller/API).
- **Database:** 18 bảng chuẩn hóa (hỗ trợ **SQLite** cho phát triển cục bộ và **PostgreSQL 16** cho môi trường Docker/Production), khóa hàng giữ tồn kho nguyên tử (*atomic stock reservation*).
- **Integrations:** 3 lớp trừu tượng Strategy Pattern (`PaymentProvider`, `ShippingProvider`, `NotificationProvider`) + mã hóa Fernet cho thông tin đăng nhập email.
- **Frontend:** SvelteKit (TypeScript) + Tailwind CSS với đủ **23 màn hình** (11 màn hình Storefront, 12 màn hình Management và route đăng nhập riêng `/login` vs `/admin/login`).

---

## Cách 1: Chạy nhanh trực tiếp trên máy (Local Dev — dùng SQLite, không cần Docker)

### 1. Chạy Backend (Terminal 1)
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
*(Nếu chưa tạo `.venv`: `python -m venv .venv`, rồi `.\.venv\Scripts\pip.exe install -r requirements.txt`)*

Backend tự động tạo bảng, sinh ảnh mẫu và seed dữ liệu khởi tạo ở lần chạy đầu tiên tại `backend/data/handmade_shop.db`.
- API Docs (Swagger UI): http://127.0.0.1:8000/docs

### 2. Chạy Frontend (Terminal 2)
```powershell
cd frontend
npm run dev
```
*(Nếu chưa cài gói: `npm install`)*

Truy cập ứng dụng tại: **http://localhost:5173**

---

## Cách 2: Chạy bằng Docker Compose (PostgreSQL 16 + Backend + Frontend)

1. Mở **Docker Desktop** và chờ Docker Engine sẵn sàng.
2. Tại thư mục gốc dự án, chạy:
```powershell
docker compose up --build
```
3. Truy cập ứng dụng tại **http://localhost:3000** (Backend API tại http://localhost:8000/docs).

---

## Tài khoản mẫu (tự động seed)

| Vai trò | Đường dẫn đăng nhập | Email | Mật khẩu |
|---|---|---|---|
| **Shop Owner / Admin** | `/admin/login` | `owner@mocnhien.vn` | `Admin@123456` |
| **Customer** | `/login` | `customer@example.com` | `Customer@123456` |

## Chạy kiểm thử tự động

```powershell
# Backend integration tests
cd backend
.\.venv\Scripts\pytest.exe -v

# Frontend typecheck & build
cd frontend
npm run check
npm run build
```
