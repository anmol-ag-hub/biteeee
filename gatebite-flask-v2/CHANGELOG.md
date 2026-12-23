# Gatebite - Development Changelog

This document tracks all major changes, features, and fixes implemented during development.

---

## 📅 Version History

### v2.0.0 - Production Ready (2026-12-23)

#### ✅ **Bill Printing System (Phase 1)**
- **Enhanced `order_bill.html` print CSS**
  - Complete `@media print` styles hiding all navigation/header elements
  - Thermal printer support (58mm/80mm) via `?thermal=1` URL param
  - Auto-print on load via `?print=1` URL param
  - Better page margins, font sizes for receipt printing
  - `window.print()` keyboard shortcut (Ctrl/Cmd+P)

- **Owner Dashboard Bill Links** (`templates/owner_dashboard.html`)
  - "Print" button → `/orders/<id>/bill?print=1` (opens new tab, auto-prints)
  - "Thermal" button → `/orders/<id>/bill?thermal=1` (optimized for thermal printers)
  - Kept "WhatsApp" button for sending via WhatsApp

- **Server-side PDF Generation** (`app.py`)
  - `GET /orders/<id>/bill.pdf` - User PDF bill (WeasyPrint + ReportLab fallback)
  - `GET /owner/orders/<id>/bill.pdf` - Owner PDF bill
  - Added `weasyprint==61.2`, `reportlab==4.2.0` to requirements

#### ✅ **Authentication System (Phase 2)**

**Database Model Extensions** (`models.py`)
- Added verification fields: `email_verified`, `phone_verified`
- Added token fields: `email_verification_token`, `phone_verification_code`, `verification_code_expires`
- Added security fields: `failed_login_attempts`, `locked_until`, `last_login`
- Added password reset: `password_reset_token`, `password_reset_expires`
- Added 2FA: `totp_secret`, `totp_enabled`, `backup_codes`
- Migration SQL in `init_db()` for existing databases

**New Services**
- `services/email_service.py` - SendGrid (prod) + Console logging (dev)
- `services/sms_service.py` - Twilio/MSG91 with rate limiting (preserved, commented)

**New Auth Templates** (`templates/auth/`)
- `verify_phone.html` - 6-digit OTP input with auto-focus
- `resend_verification.html` - Resend email verification
- `forgot_password.html` - Password reset request
- `reset_password.html` - New password with strength indicator
- `setup_2fa.html` - QR code + backup codes for TOTP setup

**Enhanced Existing Templates**
- `templates/login.html` - 2FA form with backup code support
- `templates/signup.html` - Password strength indicator & requirements
- `templates/profile.html` - Security section (2FA, phone/email verification, password change)

**Auth Routes** (`app.py`)
- Email verification: `/verify-email/<token>`, `/resend-verification`
- Phone verification: `/verify-phone`, `/send-otp` (AJAX)
- Password reset: `/forgot-password`, `/reset-password/<token>`
- 2FA: `/2fa/setup` (QR + backup codes), `/2fa/disable`
- Enhanced login: 2FA challenge for shop owners/admins
- Enhanced signup: Password strength requirements (8+ chars, upper, lower, number, special)
- Account lockout: 5 failed attempts → 15 min lockout
- Rate limiting via Flask-Limiter

#### ✅ **Security Hardening**
- Mandatory env validation: `SECRET_KEY` and `DATABASE_URL` required in production
- Security headers on every response:
  - `X-Frame-Options: DENY`
  - `X-Content-Type-Options: nosniff`
  - `X-XSS-Protection: 1; mode=block`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Content-Security-Policy` (configured for Tailwind/Google Fonts)
  - `Strict-Transport-Security` (when HTTPS)
- Cookie security: `HttpOnly`, `SameSite=Lax`, `Secure` (HTTPS only)
- Session lifetime: 30 days

#### ✅ **Production Deployment**
- `.env.example` - Template for production environment variables
- `render.yaml` - Render deployment config (Web + PostgreSQL + Redis)
- `Procfile` - Gunicorn process definition
- `README.md` - Complete deployment guide
- `requirements.txt` - Added `redis==5.0.1`, `weasyprint`, `reportlab`, `flask-limiter`, `pyotp`, `qrcode`

---

### v1.0.0 - Original Codebase (Pre-existing)

#### Core Features
- Flask + SQLAlchemy + PostgreSQL
- College/Shop/Menu/Order models
- Student ordering flow (cart → order → bill)
- Shop owner dashboard (orders, menu, bills, analytics)
- Admin panel (colleges, shops, users, orders)
- Tailwind CSS + vanilla JS frontend

---

## 🏗️ File Structure Changes

```
gatebite-flask-v2/
├── app.py                 # Major updates: auth routes, PDF endpoints, security headers
├── models.py              # Extended User model with auth fields
├── seed.py                # Sample data (unchanged)
├── services/
│   ├── email_service.py   # NEW: SendGrid + Console (original SMTP/Twilio commented)
│   └── sms_service.py     # Preserved (commented) for future use
├── templates/
│   ├── auth/              # NEW: 5 auth templates
│   │   ├── verify_phone.html
│   │   ├── resend_verification.html
│   │   ├── forgot_password.html
│   │   ├── reset_password.html
│   │   └── setup_2fa.html
│   ├── order_bill.html    # UPDATED: Enhanced print CSS
│   ├── owner_dashboard.html # UPDATED: Print/Thermal/PDF buttons
│   ├── login.html         # UPDATED: 2FA form
│   ├── signup.html        # UPDATED: Password strength
│   ├── profile.html       # UPDATED: Security section
│   └── ...                # Other templates (unchanged)
├── tests/
│   └── test_backend.py    # 37 integration tests (all passing)
├── render.yaml            # NEW: Render deployment config
├── Procfile               # NEW: Gunicorn process
├── .env.example           # NEW: Environment template
├── README.md              # UPDATED: Complete deployment guide
├── CHANGELOG.md           # THIS FILE
└── requirements.txt       # UPDATED: Added deps
```

---

## 🧪 Test Results

```
=== BACKEND SUITE: 37 passed, 0 failed ===

Core Routes:     9/9 passing
Auth Protection: 9/9 passing
Student Flow:    5/5 passing
Admin Panel:     14/14 passing
```

---

## 🔧 Dependencies Added

| Package | Version | Purpose |
|---------|---------|---------|
| `flask-limiter` | 3.8.0 | Rate limiting on auth endpoints |
| `flask-wtf` | 1.2.1 | CSRF protection |
| `pyotp` | 2.9.0 | TOTP 2FA |
| `qrcode` | 7.4.2 | 2FA QR codes |
| `weasyprint` | 61.2 | PDF generation (primary) |
| `reportlab` | 4.2.0 | PDF generation (fallback) |
| `redis` | 5.0.1 | Rate limiting storage |
| `sendgrid` | (existing) | Email delivery |

---

## 🚀 Deployment Configuration

### Render Services (via `render.yaml`)
- **Web Service**: `gatebite` (Python, gunicorn, 2 workers, 4 threads)
- **PostgreSQL**: `gatebite-db` (free tier)
- **Redis**: `gatebite-redis` (free tier, for rate limiting)

### Required Environment Variables (Render Dashboard)
| Variable | Value |
|----------|-------|
| `SENDGRID_API_KEY` | From SendGrid (free 100/day) |
| `EMAIL_FROM` | `maddrina.shop@gmail.com` (in render.yaml) |
| `EMAIL_FROM_NAME` | `gatebite` (in render.yaml) |
| `FRONTEND_URL` | `https://biteeee-1.onrender.com` (in render.yaml) |

### Auto-configured by Render
- `DATABASE_URL` → from `gatebite-db`
- `RATELIMIT_STORAGE_URL` → from `gatebite-redis`
- `SECRET_KEY` → auto-generated

---

## 🔐 Authentication Features Summary

| Feature | Implementation |
|---------|----------------|
| Email Verification | Required before account activation |
| Phone OTP | Preserved (Twilio) - commented, ready to enable |
| TOTP 2FA | QR code + 8 backup codes |
| Password Reset | Token-based, 1hr expiry |
| Account Lockout | 5 failed → 15 min |
| Rate Limiting | 200/day, 50/hr per IP |
| Password Policy | 8+ chars, upper, lower, number, special |
| Session Security | HttpOnly, SameSite=Lax, Secure (HTTPS) |

---

## 📝 Notes for Future Development

1. **Phone OTP**: Code preserved in `services/sms_service.py` and `app.py` routes - uncomment and add Twilio credentials to enable
2. **SMTP Fallback**: Original Gmail SMTP code preserved in `services/email_service.py` - uncomment `EMAIL_PROVIDER=smtp` to use
3. **MSG91 Support**: Indian SMS provider code preserved in `services/sms_service.py`
4. **SendGrid Alternative**: Can switch to SMTP by setting `EMAIL_PROVIDER=smtp` and adding SMTP credentials

---

## 📌 Quick Reference Commands

```bash
# Local development
cp .env.example .env
# Edit .env with local PostgreSQL credentials
python -c "from app import init_db; init_db()"
python app.py

# Run tests
DATABASE_URL=postgresql://user:pass@localhost:5432/gatebite python tests/test_backend.py

# Deploy
git add .
git commit -m "message"
git push origin main  # Auto-deploys to Render
```

---

*Last Updated: 2026-12-23*
*All 37 backend tests passing*
*Production-ready for Render deployment*