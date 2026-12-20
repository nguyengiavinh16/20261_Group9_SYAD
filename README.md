# Handmade Shop Online Store & Management System

An online storefront and management system for a handmade craft shop (**Moc Nhien Handmade**), implemented in alignment with the revised analysis and design documentation in [`report/`](report/):

- **Backend:** Python + FastAPI + SQLAlchemy 2.0 + Pydantic v2 (`ConfigDict(extra="forbid")` to prevent mass-assignment across the Controller/API layer).
- **Database:** 18 normalized tables (supports **SQLite** for local development and **PostgreSQL 16** for Docker/Production) with atomic stock reservation.
- **Integrations:** 3 abstract Strategy Pattern layers (`PaymentProvider`, `ShippingProvider`, `NotificationProvider`) + Fernet encryption for email credentials.
- **Frontend:** SvelteKit (TypeScript) + Tailwind CSS with **23 screens** (11 Storefront screens, 12 Management screens, and separate login routes at `/login` and `/admin/login`).

---

## Option 1: Run Locally (Local Dev — SQLite, no Docker required)

### 1. Start the Backend (Terminal 1)
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
*(If `.venv` has not been created yet: `python -m venv .venv`, then `.\.venv\Scripts\pip.exe install -r requirements.txt`)*

On first startup, the backend automatically creates all tables, generates sample SVG product images, and seeds initial data at `backend/data/handmade_shop.db`.
- API Docs (Swagger UI): http://127.0.0.1:8000/docs

### 2. Start the Frontend (Terminal 2)
```powershell
cd frontend
npm run dev
```
*(If packages are not installed yet: `npm install`)*

Open the application at: **http://localhost:5173**

---

## Option 2: Run with Docker Compose (PostgreSQL 16 + Backend + Frontend)

1. Open **Docker Desktop** and wait until the Docker Engine is ready.
2. From the project root directory, run:
```powershell
docker compose up --build
```
3. Open the application at **http://localhost:3000** (Backend API docs at http://localhost:8000/docs).

---

## Seeded Accounts (automatically created)

| Role | Login Route | Email | Password |
|---|---|---|---|
| **Shop Owner / Admin** | `/admin/login` | `owner@mocnhien.vn` | `Admin@123456` |
| **Customer** | `/login` | `customer@example.com` | `Customer@123456` |

## Automated Testing

```powershell
# Backend integration tests
cd backend
.\.venv\Scripts\pytest.exe -v

# Frontend typecheck & build
cd frontend
npm run check
npm run build
```
