# GateBite — Database Schema & Architecture

## PostgreSQL vs SQLite: Which should you use?

| Factor | SQLite | PostgreSQL |
|---|---|---|
| Local setup | Zero install (single file `gatebite.db`) | Requires installing server / Docker |
| Concurrency | Good for low/medium traffic (single writer) | Built for many simultaneous students & shop owners |
| Production hosting | Not ideal on multi-instance / ephemeral clouds | Industry standard (Render, Railway, Supabase, Neon, RDS) |
| Data types & constraints | Basic | Strong (`ENUM`, `JSONB`, strict `FK`, partial indexes) |

**Recommended approach:**
- **Now (Development):** Use **SQLite** via **Flask-SQLAlchemy** so you can move fast with zero setup.
- **When deploying (Production):** Switch to **PostgreSQL** simply by changing one environment variable:
  ```env
  DATABASE_URL=postgresql://user:password@host:5432/gatebite
  ```
Because SQLAlchemy abstracts both databases, you write your models once and upgrade cleanly with zero code rewrites.

---

## Core Business Rules Enforced by the Schema

1. **1 Shop = 1 College** (`shops.college_id` NOT NULL FK → `colleges.id`)
2. **1 Shop Owner Account = 1 Shop** (`shops.owner_id` UNIQUE NOT NULL FK → `users.id`)
3. **1 Student = 1 Fixed College** (`users.college_id` FK → `colleges.id`, set on signup)
4. **Custom Store URL / Domain per Shop** (`shops.slug` UNIQUE, `shops.custom_domain` UNIQUE nullable)
5. **1 Order = 1 Shop** (single-shop cart enforcement; `orders.shop_id` FK)
6. **Direct Payment Clarity** (`payment_recorded` defaults `FALSE`; only marked `TRUE` when the shop owner explicitly records `UPI` or `Cash`)
7. **Verified Reviews Only** (`reviews.order_id` UNIQUE FK → `orders.id`, created only when `orders.status = 'Delivered'`)

---

## Entity-Relationship Diagram

```mermaid
erDiagram
    COLLEGES ||--o{ USERS : "has students"
    COLLEGES ||--o{ SHOPS : "has food shops"
    COLLEGES ||--o{ ORDERS : "belongs to"
    USERS ||--o| SHOPS : "owns (1:1)"
    USERS ||--o{ ORDERS : "places"
    SHOPS ||--o{ MENU_ITEMS : "lists"
    CATEGORIES ||--o{ MENU_ITEMS : "groups"
    SHOPS ||--o{ ORDERS : "receives"
    ORDERS ||--|{ ORDER_ITEMS : "contains"
    MENU_ITEMS ||--o{ ORDER_ITEMS : "snapshot from"
    ORDERS ||--o| REVIEWS : "verified review (1:1)"
    SHOPS ||--o{ REVIEWS : "rated by"
    ORDERS ||--o{ WHATSAPP_LOGS : "bill ticket logs"
```

---

## Tables

### 1. `colleges`
Master list of campuses on the platform.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `name` | String(160) | NOT NULL, UNIQUE | Full college name |
| `short_name` | String(60) | NOT NULL | Display label |
| `city` | String(80) | NOT NULL | City name |
| `address` | String(255) | NOT NULL | Main gate / campus address |
| `logo_url` | String(500) | Nullable | Campus logo |
| `active` | Boolean | NOT NULL, DEFAULT `true` | Hide/show college |
| `created_at` | DateTime | NOT NULL | UTC timestamp |

---

### 2. `users`
Unified accounts table for Students, Shop Owners, and Admins.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `name` | String(120) | NOT NULL | Full name |
| `email` | String(160) | NOT NULL, UNIQUE, INDEX | Login identifier |
| `phone` | String(30) | NOT NULL | Phone / WhatsApp number |
| `password_hash` | String(255) | NOT NULL | Hashed via Werkzeug |
| `role` | String(20) | NOT NULL | `student` \| `owner` \| `admin` |
| `status` | String(20) | NOT NULL, DEFAULT `active` | `active` \| `suspended` |
| `college_id` | Integer | FK → `colleges.id`, Nullable | Fixed college for students |
| `hostel` | String(120) | Nullable | Saved hostel / block |
| `room_number` | String(40) | Nullable | Saved room number |
| `created_at` | DateTime | NOT NULL | UTC timestamp |

---

### 3. `shops`
Every food shop or home kitchen. **1 shop belongs to 1 college and 1 owner.**

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `owner_id` | Integer | FK → `users.id`, UNIQUE, NOT NULL | Enforces 1 owner = 1 shop |
| `college_id` | Integer | FK → `colleges.id`, NOT NULL, INDEX | Enforces 1 shop = 1 college |
| `name` | String(140) | NOT NULL | Shop / kitchen name |
| `slug` | String(100) | UNIQUE, NOT NULL, INDEX | Shareable URL (`/<slug>`) |
| `custom_domain` | String(160) | UNIQUE, Nullable | Optional (`order.myshop.com`) |
| `tagline` | String(200) | Nullable | Short subtitle |
| `description` | Text | Nullable | About the shop |
| `cuisine_label` | String(120) | Nullable | e.g. `Rolls, Fast Food` |
| `is_home_kitchen` | Boolean | NOT NULL, DEFAULT `false` | Shop vs home kitchen |
| `logo_url` | String(500) | Nullable | Shop logo |
| `cover_url` | String(500) | Nullable | Hero banner image |
| `phone` | String(30) | NOT NULL | Contact number |
| `whatsapp_number` | String(30) | NOT NULL | Shop WhatsApp |
| `address` | String(255) | NOT NULL | Gate / street address |
| `opening_time` | String(10) | DEFAULT `'09:00'` | 24h `HH:MM` |
| `closing_time` | String(10) | DEFAULT `'22:30'` | 24h `HH:MM` |
| `is_open` | Boolean | NOT NULL, DEFAULT `true` | Manual open/close toggle |
| `approval_status` | String(20) | NOT NULL, DEFAULT `'pending'` | `pending` \| `approved` \| `rejected` |
| `active` | Boolean | NOT NULL, DEFAULT `false` | Admin activate/suspend |
| `verified` | Boolean | NOT NULL, DEFAULT `false` | Verified badge |
| `delivery_available` | Boolean | NOT NULL, DEFAULT `true` | Toggle delivery |
| `delivery_charge` | Integer | NOT NULL, DEFAULT `15` | Flat delivery fee |
| `prep_time_minutes` | Integer | NOT NULL, DEFAULT `20` | Estimated prep time |
| `offer_banner` | String(160) | Nullable | Promo ribbon text |
| `rating` | Float | NOT NULL, DEFAULT `0.0` | Cached average rating |
| `review_count` | Integer | NOT NULL, DEFAULT `0` | Cached review count |
| `created_at` | DateTime | NOT NULL | UTC timestamp |

---

### 4. `categories`
Platform-wide food categories (Rolls, Biryani, Tiffin, Pizza, etc.).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `name` | String(80) | NOT NULL, UNIQUE | Display name |
| `slug` | String(80) | NOT NULL, UNIQUE | URL filter slug |
| `image_url` | String(500) | Nullable | Circular thumbnail |
| `active` | Boolean | NOT NULL, DEFAULT `true` | Show/hide |

---

### 5. `menu_items`
Dishes listed by each shop.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `shop_id` | Integer | FK → `shops.id`, NOT NULL, INDEX | Owning shop |
| `category_id` | Integer | FK → `categories.id`, Nullable | Food category |
| `name` | String(140) | NOT NULL | Dish name |
| `description` | Text | Nullable | Short description |
| `price` | Integer | NOT NULL | Price in INR |
| `is_veg` | Boolean | NOT NULL, DEFAULT `true` | Veg/Non-Veg mark |
| `available` | Boolean | NOT NULL, DEFAULT `true` | In-stock / Sold out |
| `popular` | Boolean | NOT NULL, DEFAULT `false` | Bestseller tag |
| `offer_tag` | String(40) | Nullable | Optional promo label |
| `image_url` | String(500) | Nullable | Dish photo |

---

### 6. `orders`
Orders placed by students for a single shop.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `order_number` | String(40) | UNIQUE, NOT NULL, INDEX | e.g. `GB-2026-1001` |
| `shop_id` | Integer | FK → `shops.id`, NOT NULL, INDEX | Single shop per order |
| `college_id` | Integer | FK → `colleges.id`, NOT NULL, INDEX | Snapshot of shop's college |
| `student_id` | Integer | FK → `users.id`, Nullable, INDEX | Logged-in student |
| `customer_name` | String(120) | NOT NULL | Snapshot at checkout |
| `customer_phone` | String(30) | NOT NULL | Snapshot for bill ticket |
| `hostel` | String(120) | Nullable | Delivery hostel / block |
| `room_number` | String(40) | Nullable | Delivery room |
| `instructions` | Text | Nullable | Order notes |
| `subtotal` | Integer | NOT NULL | Sum of line items |
| `delivery_charge` | Integer | NOT NULL, DEFAULT `0` | Delivery fee |
| `total` | Integer | NOT NULL | `subtotal + delivery_charge` |
| `status` | String(30) | NOT NULL, INDEX | `Pending` → `Accepted` → `Preparing` → `Ready` → `Out for Delivery` → `Delivered` / `Rejected` / `Cancelled` |
| `payment_recorded` | Boolean | NOT NULL, DEFAULT `false` | Only true when shop marks paid |
| `payment_method` | String(20) | Nullable | `UPI` \| `Cash` |
| `payment_recorded_at` | DateTime | Nullable | When payment was marked |
| `created_at` | DateTime | NOT NULL, INDEX | Order time |
| `updated_at` | DateTime | NOT NULL | Last status change |

---

### 7. `order_items`
Immutable line-item snapshot per order (preserves old bills even if menu prices change later).

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `order_id` | Integer | FK → `orders.id`, NOT NULL, INDEX | Parent order |
| `menu_item_id` | Integer | FK → `menu_items.id`, Nullable | Original dish (optional ref) |
| `name` | String(140) | NOT NULL | Dish name at order time |
| `price` | Integer | NOT NULL | Unit price at order time |
| `quantity` | Integer | NOT NULL | Quantity ordered |
| `total` | Integer | NOT NULL | `price * quantity` |

---

### 8. `reviews`
Verified customer feedback tied strictly to a delivered order.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `shop_id` | Integer | FK → `shops.id`, NOT NULL, INDEX | Reviewed shop |
| `order_id` | Integer | FK → `orders.id`, UNIQUE, NOT NULL | 1 review per delivered order |
| `student_id` | Integer | FK → `users.id`, Nullable | Reviewer |
| `rating` | Integer | NOT NULL | 1–5 |
| `food_quality_rating` | Integer | NOT NULL | 1–5 |
| `comment` | Text | Nullable | Feedback text |
| `created_at` | DateTime | NOT NULL | Timestamp |

---

### 9. `whatsapp_logs`
Tracks automatic bill ticket delivery once a shop accepts an order.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Auto-increment |
| `order_id` | Integer | FK → `orders.id`, NOT NULL, INDEX | Related order |
| `recipient_phone` | String(30) | NOT NULL | Student phone |
| `recipient_role` | String(20) | NOT NULL | `student` \| `owner` |
| `channel` | String(20) | NOT NULL | `cloud_api` \| `wa_link` |
| `status` | String(20) | NOT NULL | `queued` \| `sent` \| `delivered` \| `failed` |
| `provider_message_id` | String(120) | Nullable | Meta WhatsApp ID |
| `created_at` | DateTime | NOT NULL | Timestamp |

---

### 10. `platform_settings`
Global configuration managed by Admin.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | Integer | PK | Single row (`id = 1`) |
| `platform_name` | String(80) | NOT NULL | e.g. `gatebite` |
| `support_email` | String(120) | Nullable | Support contact |
| `currency_symbol` | String(8) | NOT NULL, DEFAULT `'₹'` | Currency prefix |
| `allow_cancel_minutes` | Integer | NOT NULL, DEFAULT `5` | Student cancel window |
