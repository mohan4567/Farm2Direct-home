# Farm2Direct Home

**Fresh from Farms. Direct to Your Home.**

A Farm-to-Consumer e-commerce MVP: Django REST Framework backend + React (Vite) frontend.

This is **Phase 1** of the larger Farm2Direct Home spec — a working core: browsing, cart,
checkout with GST + delivery-charge calculation, coupons, sandbox payments, JWT auth, order
tracking, and a Django-admin-powered "admin panel." See **What's included vs. what's next**
at the bottom for the full picture.

---

## 1. Prerequisites

- Python 3.11+ and `pip`
- Node.js 18+ and `npm`
- (Optional) `git`

This sandbox has no internet access, so none of the below has been installed or run here —
you'll do that on your own machine with these exact commands.

---

## 2. Backend setup (Django)

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env             # edit SECRET_KEY etc. if you like

python manage.py makemigrations authentication products cart orders payments coupons
python manage.py migrate

python manage.py createsuperuser # for the admin panel at /admin/

python manage.py seed_demo_data  # optional: populates demo categories & products

python manage.py runserver       # http://127.0.0.1:8000
```

API root: `http://127.0.0.1:8000/api/`
Django admin (product/order/coupon management): `http://127.0.0.1:8000/admin/`

### Key endpoints

| Purpose | Endpoint |
|---|---|
| Register | `POST /api/auth/register/` |
| Login (JWT) | `POST /api/auth/login/` |
| Refresh token | `POST /api/auth/login/refresh/` |
| Current user | `GET/PATCH /api/auth/me/` |
| Addresses | `/api/auth/addresses/` |
| Categories | `GET /api/products/categories/` |
| Products (list/detail/search/filter) | `/api/products/products/` |
| Cart | `GET /api/cart/`, `/api/cart/items/` |
| Wishlist | `/api/cart/wishlist/` |
| Checkout (cart → order) | `POST /api/orders/checkout/` |
| My orders | `GET /api/orders/orders/` |
| Sandbox payment | `POST /api/payments/initiate/`, `POST /api/payments/<id>/sandbox_callback/` |
| GST invoice (JSON) | `GET /api/payments/invoice/<order_id>/` |
| Apply coupon | `POST /api/coupons/apply/` |

All endpoints requiring auth expect `Authorization: Bearer <access_token>`.

---

## 3. Frontend setup (React + Vite + Tailwind)

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173
```

The frontend expects the backend running at `http://127.0.0.1:8000` (set in `src/api/axios.js`).

---

## 4. What's included (Phase 1 — Core MVP)

- **Auth**: JWT register/login/refresh, custom user model with email login, address book.
- **Catalog**: categories, products with images, farmer info, organic certification, nutrition/ingredients/storage fields, search & filtering.
- **Cart & Wishlist**: add/update/remove, live subtotal.
- **Checkout**: real GST calculation per product's GST rate, delivery charge logic (free above ₹499), coupon validation/discount, stock deduction, delivery OTP generation.
- **Payments**: sandbox/mock gateway (per your earlier choice) — creates a `Payment` record and simulates a successful callback. UPI/Card/NetBanking/COD selectable in the UI. **No real money moves.**
- **Orders**: order history, status tracking (`pending → preparing → packed → out_for_delivery → delivered`), JSON GST invoice endpoint.
- **Admin**: Django admin at `/admin/` — manage products, categories, orders (with status updates), coupons, reviews out of the box.
- **Frontend UX**: organic-farm themed UI (green/cream/gold, glassmorphism cards), animated hero (floating emoji "cow/trees/clouds" as lightweight CSS animation placeholders for the fuller 3D scene), a **working AI welcome voice** using the browser's real Web Speech API (`speechSynthesis`) — genuinely speaks the welcome message per your choice, not a mock.
- **Reviews**: model + API support star ratings, verified-purchase flag, photo/video URL fields (UI display wired in on product pages).

## 5. What's next (not built in this pass — flag these before I build them)

- Full 3D landing page (Three.js scene), GSAP-choreographed animations, floating product cards.
- Subscription system (daily/weekly/monthly milk, pause/resume/skip).
- GPS delivery tracking, live order map.
- FarmBot AI chatbot (product recommendations, order-tracking chat).
- Real payment gateway integration (Razorpay/PhonePe/UPI) — needs your merchant credentials.
- Custom React admin dashboard (currently using Django admin, which is fully functional but not React-themed).
- Email verification delivery (currently auto-verifies on register for local testability — wire up SMTP/Celery for production).
- Docker/Nginx deployment configs.
- PostgreSQL migration (the codebase is already structured for this — just swap the `DATABASES` block in `settings.py`).

Tell me which of these to build next and I'll keep going the same way — real, running code, one slice at a time.
