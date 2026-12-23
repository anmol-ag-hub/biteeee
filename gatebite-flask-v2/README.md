# gatebite - Campus Food Delivery Platform

A Flask-based food ordering platform for college campuses with shop management, real-time orders, and bill printing.

## Features

- **Student Ordering**: Browse shops, add to cart, place orders with campus delivery
- **Shop Owner Dashboard**: Manage menu, orders, customers, bills, analytics
- **Admin Panel**: Platform-wide management of colleges, shops, users, orders
- **Bill Printing**: A4, thermal (58mm/80mm), and PDF generation
- **Authentication**: Email verification, phone OTP, 2FA (TOTP), password reset, account lockout
- **Real-time**: Polling for new orders, live notifications

## Tech Stack

- **Backend**: Flask 3.1, SQLAlchemy, PostgreSQL
- **Frontend**: Server-rendered templates, Tailwind CSS, vanilla JS
- **Auth**: Session-based with email/phone verification, TOTP 2FA, rate limiting
- **PDF**: WeasyPrint + ReportLab fallback
- **Deployment**: Render (PostgreSQL + Redis + Web Service)

## Quick Start (Local Development)

```bash
# 1. Clone and enter directory
cd gatebite-flask-v2

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env from example
cp .env.example .env
# Edit .env with your local PostgreSQL credentials

# 5. Initialize database
python -c "
import os
os.environ['DATABASE_URL'] = 'postgresql://postgres:password@localhost:5432/gatebite'
from app import init_db
init_db()
print('Database initialized!')
"

# 6. Run development server
python app.py
# Visit http://localhost:5001
```

## Production Deployment (Render)

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/gatebite.git
git push -u origin main
```

### 2. Create Render Services

**Option A: Using render.yaml (Recommended)**
1. Connect your GitHub repo to Render
2. Render will detect `render.yaml` and prompt to create:
   - **Web Service**: `gatebite` (Python)
   - **PostgreSQL**: `gatebite-db`
   - **Redis**: `gatebite-redis` (for rate limiting)

**Option B: Manual Setup**
1. **PostgreSQL Database**: Create "gatebite-db" (Free tier OK for testing)
2. **Redis**: Create "gatebite-redis" (Free tier)
3. **Web Service**: 
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120 app:app`

### 3. Configure Environment Variables (Render Dashboard)

| Variable | Value | Source |
|----------|-------|--------|
| `DATABASE_URL` | Auto-connected from `gatebite-db` | Database |
| `SECRET_KEY` | Auto-generated | Generate in Render |
| `FORCE_HTTPS` | `true` | Manual |
| `SMTP_HOST` | `smtp.gmail.com` | Manual |
| `SMTP_PORT` | `587` | Manual |
| `SMTP_USER` | Your Gmail | Manual |
| `SMTP_PASSWORD` | Gmail App Password | Manual |
| `EMAIL_FROM` | `noreply@yourdomain.com` | Manual |
| `TWILIO_ACCOUNT_SID` | Your Twilio SID | Manual |
| `TWILIO_AUTH_TOKEN` | Your Twilio Token | Manual |
| `TWILIO_PHONE_NUMBER` | `+15551234567` | Manual |
| `FRONTEND_URL` | `https://your-app.onrender.com` | Manual |
| `RATELIMIT_STORAGE_URL` | Auto-connected from Redis | Redis |

**Important**: For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833), not your regular password.

### 4. Deploy
- Push to `main` branch → Auto-deploys
- First deploy runs `init_db()` to create tables and seed data
- Check logs for any migration issues

## Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `SECRET_KEY` | Yes | Flask secret (32+ chars) |
| `FORCE_HTTPS` | Yes | `true` for production |
| `SMTP_HOST` | Yes* | SMTP server for emails |
| `SMTP_PORT` | Yes* | SMTP port (587) |
| `SMTP_USER` | Yes* | SMTP username |
| `SMTP_PASSWORD` | Yes* | SMTP password/app password |
| `EMAIL_FROM` | Yes* | Sender email address |
| `TWILIO_ACCOUNT_SID` | Yes* | Twilio Account SID |
| `TWILIO_AUTH_TOKEN` | Yes* | Twilio Auth Token |
| `TWILIO_PHONE_NUMBER` | Yes* | Twilio phone number |
| `FRONTEND_URL` | Yes | Your app URL (for email links) — e.g., `https://biteeee-1.onrender.com` |
| `RATELIMIT_STORAGE_URL` | No | Redis URL for rate limiting |
| `SENDGRID_API_KEY` | No | Alternative to SMTP |
| `LOG_LEVEL` | No | `INFO` or `DEBUG` |

*Required for authentication (email verification, password reset, OTP)

## Default Accounts (After First Deploy)

| Role | Email | Password |
|------|-------|----------|
| Admin | `admin@gatebite.local` | `admin123` |

**Change the admin password immediately after first login!**

## Project Structure

```
gatebite-flask-v2/
├── app.py              # Main Flask application
├── models.py           # SQLAlchemy models
├── seed.py             # Sample data seeding
├── services/
│   ├── email_service.py   # Email (SMTP/SendGrid)
│   └── sms_service.py     # SMS/OTP (Twilio/MSG91)
├── templates/          # Jinja2 templates
│   ├── auth/            # Auth pages (login, signup, verify, reset, 2FA)
│   └── *.html           # Main pages
├── static/             # Static assets (uploads)
├── tests/              # Backend integration tests
├── render.yaml         # Render deployment config
├── Procfile            # Gunicorn process definition
├── requirements.txt    # Python dependencies
└── .env.example        # Environment template
```

## Key Endpoints

### Public
- `GET /` - Home (college selection)
- `GET /shops?college_id=X` - Shop listing
- `GET /shop/<username>` - Shop menu
- `GET /cart` - Shopping cart
- `POST /orders` - Place order
- `GET /login` / `POST /login` - Login with 2FA
- `GET /signup` / `POST /signup` - Register (email verification required)
- `GET /verify-email/<token>` - Email verification
- `GET /forgot-password` / `POST /forgot-password` - Password reset request
- `GET /reset-password/<token>` / `POST /reset-password/<token>` - Password reset

### Student (Authenticated)
- `GET /orders` - Order history
- `GET /orders/<id>/bill` - View bill
- `GET /orders/<id>/bill?print=1` - Auto-print bill
- `GET /orders/<id>/bill?thermal=1` - Thermal printer format
- `GET /orders/<id>/bill.pdf` - Download PDF bill
- `GET /profile` - Profile & addresses
- `GET /verify-phone` - Phone OTP verification
- `GET /2fa/setup` - 2FA setup (if enabled)

### Shop Owner
- `GET /owner/dashboard` - Dashboard with orders, bills, customers
- `GET /owner/menu` - Menu management
- `GET /owner/settings` - Shop settings
- `GET /owner/orders/<id>/bill` - Order bill

### Admin
- `GET /admin` - Platform dashboard
- `GET /admin/shops/<id>` - Shop management

## Testing

```bash
# Run backend tests (requires PostgreSQL)
DATABASE_URL=postgresql://user:pass@localhost:5432/gatebite python tests/test_backend.py
```

## Production Checklist

- [ ] Set strong `SECRET_KEY` (32+ chars)
- [ ] Configure real SMTP (Gmail App Password or SendGrid)
- [ ] Configure Twilio for SMS/OTP
- [ ] Set `FORCE_HTTPS=true`
- [ ] Set `FRONTEND_URL` to your Render URL
- [ ] Connect Redis for rate limiting
- [ ] Change admin password after first login
- [ ] Configure custom domain (optional)
- [ ] Set up monitoring/alerts (Render provides basic metrics)

## License

MIT License - feel free to use for your campus!