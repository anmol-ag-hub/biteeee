import os
import re
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
from dotenv import load_dotenv
from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from models import db, College, Shop, MenuItem, User, Order, OrderItem, UserAddress
from seed import seed_colleges, seed_shops, seed_menu_items

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
db_url = os.getenv(
    "DATABASE_URL", "postgresql://postgres:123@localhost:5432/gatebite"
)
if db_url.startswith("postgres://"):
    db_url = "postgresql://" + db_url[len("postgres://"):]
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB max upload
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("FORCE_HTTPS", "false").lower() in ("1", "true", "yes")

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads")
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def save_uploaded_image(file_obj):
    if not file_obj or not file_obj.filename:
        return None
    safe_name = secure_filename(file_obj.filename)
    if "." not in safe_name:
        return None
    ext = safe_name.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return None
    filename = f"{uuid.uuid4().hex}.{ext}"
    file_obj.save(os.path.join(UPLOAD_FOLDER, filename))
    return url_for("static", filename=f"uploads/{filename}")


def slugify_username(raw):
    slug = re.sub(r"[^a-z0-9]+", "-", (raw or "").strip().lower()).strip("-")
    return slug[:70]


def generate_unique_shop_username(base_text, exclude_shop_id=None):
    base = slugify_username(base_text) or "shop"
    candidate = base
    suffix = 2
    while True:
        q = Shop.query.filter_by(username=candidate)
        if exclude_shop_id is not None:
            q = q.filter(Shop.id != exclude_shop_id)
        if not q.first():
            return candidate
        candidate = f"{base[:64]}-{suffix}"
        suffix += 1


def backfill_shop_usernames():
    missing = Shop.query.filter(
        db.or_(Shop.username.is_(None), Shop.username == "")
    ).order_by(Shop.id.asc()).all()
    if not missing:
        return
    for shop in missing:
        shop.username = generate_unique_shop_username(shop.name, exclude_shop_id=shop.id)
    db.session.commit()

db.init_app(app)


def normalize_identifier(raw):
    val = (raw or "").strip()
    if "@" in val:
        return val.lower()
    digits = re.sub(r"\D", "", val)
    if len(digits) == 12 and digits.startswith("91"):
        return digits[2:]
    return digits or val.lower()


def normalize_phone_10(raw):
    digits = "".join(ch for ch in str(raw or "") if ch.isdigit())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits if len(digits) == 10 else None


@app.context_processor
def inject_current_user():
    user_id = session.get("user_id")
    current_user = db.session.get(User, user_id) if user_id else None
    if current_user and not current_user.active:
        session.clear()
        current_user = None
    return {
        "current_user": current_user,
        "admin_contact": os.getenv("ADMIN_CONTACT", os.getenv("ADMIN_IDENTIFIER", "admin@gatebite.local")),
    }

INSPIRATION_CATEGORIES = [
    {
        "name": "Rolls",
        "image": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=300&q=80",
    },
    {
        "name": "Biryani",
        "image": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=300&q=80",
    },
    {
        "name": "Tiffin",
        "image": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=300&q=80",
    },
    {
        "name": "Pizza",
        "image": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=300&q=80",
    },
    {
        "name": "Burger",
        "image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=300&q=80",
    },
    {
        "name": "Dosa",
        "image": "https://images.unsplash.com/photo-1630383249896-424e482df921?auto=format&fit=crop&w=300&q=80",
    },
    {
        "name": "Chai",
        "image": "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=300&q=80",
    },
    {
        "name": "Cake",
        "image": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=300&q=80",
    },
]


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.errorhandler(404)
def page_not_found(_err):
    return (
        render_template(
            "error.html",
            code=404,
            title="Page not found",
            message="The page or shop you're looking for doesn't exist or may have moved.",
        ),
        404,
    )


@app.errorhandler(500)
def internal_server_error(_err):
    db.session.rollback()
    return (
        render_template(
            "error.html",
            code=500,
            title="Something went wrong",
            message="We hit an unexpected error. Please try again in a moment.",
        ),
        500,
    )


@app.route("/favicon.ico")
def favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<rect width="32" height="32" rx="8" fill="#E23744"/>'
        '<g fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" transform="translate(5 5) scale(0.92)">'
        '<path d="m16 2-2.3 2.3a3 3 0 0 0 0 4.2l1.8 1.8a3 3 0 0 0 4.2 0L22 8"/>'
        '<path d="M15 15 3.3 3.3a4.2 4.2 0 0 0 0 6l7.3 7.3c.7.7 2 .7 2.8 0L15 15Zm0 0 7 7"/>'
        '<path d="m2.1 21.8 6.4-6.3"/><path d="m19 5-7 7"/>'
        '</g></svg>'
    )
    return app.response_class(svg, mimetype="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


@app.route("/")
def home():
    q = (request.args.get("college") or "").strip()
    all_colleges = College.query.filter_by(active=True).order_by(College.name).all()

    if q:
        pattern = f"%{q}%"
        colleges = (
            College.query.filter_by(active=True)
            .filter(
                db.or_(
                    College.name.ilike(pattern),
                    College.short_name.ilike(pattern),
                    College.city.ilike(pattern),
                )
            )
            .order_by(College.name)
            .all()
        )
    else:
        colleges = all_colleges

    return render_template(
        "index.html",
        colleges=colleges,
        all_colleges=all_colleges,
        search_query=q,
    )


@app.route("/shops")
def shops():
    college_id = request.args.get("college_id", type=int)
    college_query = (request.args.get("college") or "").strip()
    q = (request.args.get("q") or "").strip()

    all_colleges = College.query.filter_by(active=True).order_by(College.name).all()
    if not all_colleges:
        return redirect(url_for("home"))

    selected_college = None
    if college_id:
        selected_college = next((c for c in all_colleges if c.id == college_id), None)
    elif college_query:
        lq = college_query.lower()
        selected_college = next(
            (
                c
                for c in all_colleges
                if c.name.lower() == lq
                or lq in c.name.lower()
                or lq in c.short_name.lower()
                or lq in c.city.lower()
            ),
            None,
        )

    if not selected_college:
        selected_college = all_colleges[0]

    query = Shop.query.filter_by(college_id=selected_college.id, active=True)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            db.or_(
                Shop.name.ilike(pattern),
                Shop.cuisines.ilike(pattern),
            )
        )
    filtered_shops = query.order_by(Shop.is_open.desc(), Shop.rating.desc(), Shop.name.asc()).all()

    return render_template(
        "shops.html",
        college=selected_college,
        all_colleges=all_colleges,
        categories=INSPIRATION_CATEGORIES,
        shops=filtered_shops,
        search_query=q,
    )


@app.route("/shop/<int:shop_id>")
def shop_detail_by_id(shop_id):
    shop = Shop.query.filter_by(id=shop_id, active=True).first()
    if not shop:
        abort(404)
    return redirect(url_for("shop_detail", username=shop.username), code=301)


@app.route("/shop/<string:username>")
def shop_detail(username):
    shop = Shop.query.filter_by(username=username, active=True).first()
    if not shop:
        abort(404)

    menu_items = (
        MenuItem.query.filter_by(shop_id=shop.id, available=True)
        .order_by(MenuItem.category.asc(), MenuItem.id.asc())
        .all()
    )
    counts = {}
    for item in menu_items:
        cat = item.category or "Menu"
        counts[cat] = counts.get(cat, 0) + 1
    category_counts = [{"name": k, "count": v} for k, v in counts.items()]

    return render_template(
        "shop_detail.html",
        shop=shop,
        college=shop.college,
        menu_items=menu_items,
        category_counts=category_counts,
        reviews=[],
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    identifier_val = ""
    if request.method == "POST":
        identifier_val = (request.form.get("identifier") or "").strip()
        password = request.form.get("password") or ""
        remember = request.form.get("remember") == "1"

        if not identifier_val or not password:
            error = "Please enter your email or phone and password."
        else:
            norm_id = normalize_identifier(identifier_val)
            user = User.query.filter_by(identifier=norm_id).first()
            if not user or not check_password_hash(user.password_hash, password):
                error = "Invalid email/phone or password."
            elif not user.active:
                reason = user.suspended_reason or "Violation of platform guidelines."
                contact = os.getenv("ADMIN_CONTACT", os.getenv("ADMIN_IDENTIFIER", "admin@gatebite.local"))
                return render_template("suspended.html", kind="account", reason=reason, contact=contact, target_name=user.name)
            else:
                if user.role == "owner":
                    user.role = "shopowner"
                    db.session.commit()
                session.clear()
                session["user_id"] = user.id
                session["role"] = user.role
                session.permanent = remember
                if user.role == "admin":
                    return redirect(url_for("admin_dashboard"))
                if user.role == "shopowner":
                    owner_shop = Shop.query.filter_by(owner_id=user.id).first()
                    return redirect(
                        url_for("owner_dashboard")
                        if owner_shop
                        else url_for("owner_register_shop")
                    )
                return redirect(url_for("shops", college_id=user.college_id))

    return render_template("login.html", error=error, identifier=identifier_val)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    all_colleges = College.query.filter_by(active=True).order_by(College.name).all()
    error = None
    form_data = {
        "name": "",
        "identifier": "",
        "college_id": "",
        "college_name": "",
        "role": "shopowner"
        if request.args.get("role") in ("shopowner", "owner")
        else "student",
    }

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        identifier_raw = (request.form.get("identifier") or "").strip()
        college_id = request.form.get("college_id", type=int)
        password = request.form.get("password") or ""
        role = request.form.get("role")
        role = "shopowner" if role in ("shopowner", "owner") else "student"

        college = db.session.get(College, college_id) if college_id else None
        form_data = {
            "name": name,
            "identifier": identifier_raw,
            "college_id": str(college_id or ""),
            "college_name": college.name if college else "",
            "role": role,
        }

        if not name or not identifier_raw:
            error = "Please enter your name and email or phone number."
        elif not college or not college.active:
            error = "Please pick a valid college from the list."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        else:
            norm_id = normalize_identifier(identifier_raw)
            existing = User.query.filter_by(identifier=norm_id).first()
            if existing:
                error = "An account with this email or phone already exists. Please sign in."
            else:
                user = User(
                    name=name,
                    identifier=norm_id,
                    password_hash=generate_password_hash(password),
                    role=role,
                    college_id=college.id,
                    active=True,
                )
                db.session.add(user)
                db.session.commit()
                session.clear()
                session["user_id"] = user.id
                session["role"] = user.role
                if user.role == "shopowner":
                    return redirect(url_for("owner_register_shop"))
                return redirect(url_for("shops", college_id=user.college_id))

    return render_template(
        "signup.html",
        all_colleges=all_colleges,
        error=error,
        form_data=form_data,
    )


@app.route("/profile", methods=["GET", "POST"])
def profile():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        session.clear()
        return redirect(url_for("login"))

    all_colleges = College.query.filter_by(active=True).order_by(College.name).all()
    error = None
    success = None

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        identifier_raw = (request.form.get("identifier") or "").strip()
        college_id = request.form.get("college_id", type=int)
        hostel = (request.form.get("hostel") or "").strip()
        room_number = (request.form.get("room_number") or "").strip()
        landmark = (request.form.get("landmark") or "").strip()
        college = db.session.get(College, college_id) if college_id else None

        if not name or not identifier_raw:
            error = "Name and email or phone cannot be empty."
        elif not college or not college.active:
            error = "Please select a valid college from the list."
        else:
            norm_id = normalize_identifier(identifier_raw)
            conflict = (
                User.query.filter(User.identifier == norm_id, User.id != user.id).first()
            )
            if conflict:
                error = "That email or phone is already used by another account."
            else:
                user.name = name
                user.identifier = norm_id
                user.college_id = college.id
                user.hostel = hostel or None
                user.room_number = room_number or None
                user.landmark = landmark or None
                db.session.commit()
                success = "Profile & default address saved."

    addresses = (
        UserAddress.query.filter_by(user_id=user.id)
        .order_by(UserAddress.is_default.desc(), UserAddress.id.desc())
        .all()
    )
    return render_template(
        "profile.html",
        user=user,
        all_colleges=all_colleges,
        addresses=addresses,
        error=error,
        success=success,
    )


@app.route("/addresses", methods=["POST"])
def add_address():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return redirect(url_for("login"))

    label = (request.form.get("label") or "Hostel").strip() or "Hostel"
    hostel = (request.form.get("hostel") or "").strip()
    room_number = (request.form.get("room_number") or "").strip() or None
    landmark = (request.form.get("landmark") or "").strip() or None
    make_default = request.form.get("is_default") == "1"

    if hostel:
        db.session.add(
            UserAddress(
                user_id=user.id,
                label=label,
                hostel=hostel,
                room_number=room_number,
                landmark=landmark,
                is_default=False,
            )
        )
        db.session.commit()

    return redirect(url_for("profile"))


@app.route("/addresses/<int:address_id>/edit", methods=["POST"])
def edit_address(address_id):
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return redirect(url_for("login"))

    addr = UserAddress.query.filter_by(id=address_id, user_id=user.id).first()
    if addr:
        label = (request.form.get("label") or addr.label).strip() or "Saved"
        hostel = (request.form.get("hostel") or "").strip()
        room_number = (request.form.get("room_number") or "").strip() or None
        landmark = (request.form.get("landmark") or "").strip() or None
        if hostel:
            addr.label = label
            addr.hostel = hostel
            addr.room_number = room_number
            addr.landmark = landmark
            db.session.commit()

    return redirect(url_for("profile"))


@app.route("/addresses/<int:address_id>/default", methods=["POST"])
def set_default_address(address_id):
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return redirect(url_for("login"))

    addr = UserAddress.query.filter_by(id=address_id, user_id=user.id).first()
    if addr:
        UserAddress.query.filter_by(user_id=user.id, is_default=True).update(
            {"is_default": False}
        )
        addr.is_default = True
        user.hostel = addr.hostel
        user.room_number = addr.room_number
        user.landmark = addr.landmark
        db.session.commit()

    return redirect(url_for("profile"))


@app.route("/addresses/<int:address_id>/delete", methods=["POST"])
def delete_address(address_id):
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return redirect(url_for("login"))

    addr = UserAddress.query.filter_by(id=address_id, user_id=user.id).first()
    if addr:
        was_default = addr.is_default
        db.session.delete(addr)
        db.session.flush()
        if was_default:
            nxt = (
                UserAddress.query.filter_by(user_id=user.id)
                .order_by(UserAddress.id.desc())
                .first()
            )
            if nxt:
                nxt.is_default = True
                user.hostel = nxt.hostel
                user.room_number = nxt.room_number
                user.landmark = nxt.landmark
        db.session.commit()

    return redirect(url_for("profile"))


@app.route("/orders", methods=["GET"])
def order_history():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        session.clear()
        return redirect(url_for("login"))

    orders = (
        Order.query.filter_by(user_id=user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("orders.html", user=user, orders=orders)


@app.route("/orders/<int:order_id>/cancel", methods=["POST"])
def cancel_order(order_id):
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return redirect(url_for("login"))

    order = Order.query.filter_by(id=order_id, user_id=user.id).first()
    if order and order.status == "Pending":
        order.status = "Cancelled"
        db.session.commit()
    return redirect(url_for("order_history"))


@app.route("/orders/<int:order_id>/bill", methods=["GET"])
def order_bill(order_id):
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return redirect(url_for("login"))

    order = Order.query.filter_by(id=order_id, user_id=user.id).first()
    if not order:
        abort(404)
    return render_template("order_bill.html", user=user, order=order)


@app.route("/orders", methods=["POST"])
def create_order():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return jsonify({"ok": False, "error": "Please log in to place an order."}), 401

    payload = request.get_json(silent=True) or {}
    try:
        shop_id = int(payload.get("shop_id") or 0)
    except (TypeError, ValueError):
        shop_id = 0
    raw_items = payload.get("items") or []

    shop = Shop.query.filter_by(id=shop_id, active=True).first()
    if not shop:
        return jsonify({"ok": False, "error": "Selected shop was not found."}), 404
    if not raw_items:
        return jsonify({"ok": False, "error": "Your cart is empty."}), 400

    # Verify items & prices strictly from PostgreSQL (1 shop per order)
    order_items = []
    subtotal = 0
    for entry in raw_items:
        try:
            item_id = int(entry.get("id"))
            qty = int(entry.get("qty"))
        except (TypeError, ValueError):
            continue
        if qty <= 0 or qty > 50:
            continue
        menu_item = MenuItem.query.filter_by(
            id=item_id, shop_id=shop.id, available=True
        ).first()
        if not menu_item:
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": "One of the items is unavailable or from a different shop.",
                    }
                ),
                400,
            )
        subtotal += menu_item.price * qty
        order_items.append(
            OrderItem(
                menu_item_id=menu_item.id,
                name=menu_item.name,
                price=menu_item.price,
                qty=qty,
            )
        )

    if not order_items:
        return jsonify({"ok": False, "error": "No valid items in cart."}), 400

    raw_phone = "".join(ch for ch in str(payload.get("phone") or "") if ch.isdigit())
    if len(raw_phone) == 12 and raw_phone.startswith("91"):
        raw_phone = raw_phone[2:]
    elif len(raw_phone) == 11 and raw_phone.startswith("0"):
        raw_phone = raw_phone[1:]
    if len(raw_phone) != 10:
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "Please enter a valid 10-digit phone number for delivery.",
                }
            ),
            400,
        )

    delivery_fee = int(shop.delivery_fee or 0)
    total = subtotal + delivery_fee

    hostel = (payload.get("hostel") or user.hostel or "").strip() or None
    room_number = (payload.get("room_number") or user.room_number or "").strip() or None
    landmark = (payload.get("landmark") or user.landmark or "").strip() or None

    # Save new extra address to user_addresses if student checked "Save this address"
    if payload.get("save_address") and hostel:
        addr_label = (payload.get("address_label") or "").strip() or "Saved"
        already_exists = UserAddress.query.filter_by(
            user_id=user.id,
            hostel=hostel,
            room_number=room_number,
        ).first()
        if not already_exists:
            db.session.add(
                UserAddress(
                    user_id=user.id,
                    label=addr_label,
                    hostel=hostel,
                    room_number=room_number,
                    landmark=landmark,
                    is_default=False,
                )
            )

    last_order = Order.query.order_by(Order.id.desc()).first()
    next_seq = 1001 + (last_order.id if last_order else 0)
    order_number = f"GB-2026-{next_seq}"

    order = Order(
        order_number=order_number,
        user_id=user.id,
        shop_id=shop.id,
        college_id=shop.college_id,
        customer_name=user.name,
        customer_phone=raw_phone,
        hostel=hostel,
        room_number=room_number,
        landmark=landmark,
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        total=total,
        status="Pending",
        items=order_items,
    )
    db.session.add(order)
    db.session.commit()

    return jsonify(
        {
            "ok": True,
            "order_number": order.order_number,
            "shop_name": shop.name,
            "total": order.total,
            "status": order.status,
            "redirect_url": url_for("order_history"),
        }
    )


@app.route("/cart")
def cart():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    addresses = (
        UserAddress.query.filter_by(user_id=user.id)
        .order_by(UserAddress.id.desc())
        .all()
        if user
        else []
    )
    return render_template("cart.html", user=user, addresses=addresses)


def get_current_shopowner():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active:
        return None
    if user.role == "owner":
        user.role = "shopowner"
        db.session.commit()
    if user.role != "shopowner":
        return None
    return user


@app.route("/owner/register-shop", methods=["GET", "POST"])
def owner_register_shop():
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    existing_shop = Shop.query.filter_by(owner_id=user.id).first()
    if existing_shop:
        return redirect(url_for("owner_dashboard"))

    all_colleges = College.query.filter_by(active=True).order_by(College.name).all()
    error = None

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        username_raw = (request.form.get("username") or "").strip()
        cuisines = (request.form.get("cuisines") or "").strip()
        address = (request.form.get("address") or "").strip()
        phone_raw = (request.form.get("phone") or "").strip()
        whatsapp_raw = (request.form.get("whatsapp") or "").strip()
        phone = normalize_phone_10(phone_raw)
        whatsapp = normalize_phone_10(whatsapp_raw) if whatsapp_raw else phone
        college_id = request.form.get("college_id", type=int) or user.college_id
        delivery_fee = request.form.get("delivery_fee", type=int) or 0
        prep_time = (request.form.get("prep_time") or "20 min").strip() or "20 min"
        offer = (request.form.get("offer") or "").strip() or None
        uploaded_img = save_uploaded_image(request.files.get("image_file"))
        image_url = uploaded_img or (request.form.get("image_url") or "").strip() or None

        college = db.session.get(College, college_id) if college_id else None
        desired_username = slugify_username(username_raw) if username_raw else ""
        if not name or not cuisines or not address or not college:
            error = "Please fill shop name, cuisines, address, and college."
        elif phone_raw and not phone:
            error = "Please enter a valid 10-digit shop phone number."
        elif whatsapp_raw and not whatsapp:
            error = "Please enter a valid 10-digit WhatsApp number."
        elif username_raw and not desired_username:
            error = "Username must contain letters or numbers."
        elif desired_username and Shop.query.filter_by(username=desired_username).first():
            error = f"Username '{desired_username}' is already taken. Try another."
        else:
            final_username = desired_username or generate_unique_shop_username(name)
            shop = Shop(
                college_id=college.id,
                owner_id=user.id,
                username=final_username,
                name=name,
                cuisines=cuisines,
                address=address,
                phone=phone,
                whatsapp=whatsapp,
                delivery_fee=max(0, delivery_fee),
                prep_time=prep_time,
                offer=offer,
                image_url=image_url,
                rating=4.5,
                is_open=True,
                active=True,
            )
            db.session.add(shop)
            db.session.commit()
            return redirect(url_for("owner_dashboard"))

    return render_template(
        "owner_register_shop.html",
        user=user,
        all_colleges=all_colleges,
        error=error,
    )


def build_whatsapp_bill_url(order):
    phone = normalize_phone_10(order.customer_phone)
    if not phone:
        return None
    lines = [
        f"*{order.shop.name if order.shop else 'gatebite'}* — Order Bill",
        f"Order: {order.order_number}",
        f"Status: {order.status}",
        "",
    ]
    for it in order.items:
        lines.append(f"• {it.qty}x {it.name} — ₹{it.price * it.qty}")
    lines.append("")
    lines.append(f"Delivery: {'Free' if order.delivery_fee == 0 else '₹' + str(order.delivery_fee)}")
    lines.append(f"*Total Bill: ₹{order.total}*")
    if order.payment_status == "Paid":
        lines.append(f"Payment: Paid via {order.payment_method or 'Direct'}")
    else:
        lines.append("Payment: Pay directly via UPI or Cash on delivery.")
    text = "\n".join(lines)
    return f"https://wa.me/91{phone}?text={quote(text)}"


@app.route("/owner/dashboard")
def owner_dashboard():
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    all_orders = (
        Order.query.filter_by(shop_id=shop.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    pending_orders = [o for o in all_orders if o.status == "Pending"]
    active_orders = [
        o for o in all_orders if o.status in ("Accepted", "Preparing", "Ready", "Out for Delivery")
    ]
    completed_orders = [o for o in all_orders if o.status == "Delivered"]
    cancelled_orders = [o for o in all_orders if o.status in ("Rejected", "Cancelled")]
    valid_orders = [o for o in all_orders if o.status not in ("Rejected", "Cancelled")]

    total_sales = sum(o.total for o in valid_orders)
    paid_orders = [o for o in valid_orders if (o.payment_status or "Unpaid") == "Paid"]
    paid_total = sum(o.total for o in paid_orders)
    paid_upi = sum(o.total for o in paid_orders if (o.payment_method or "").upper() == "UPI")
    paid_cash = sum(o.total for o in paid_orders if (o.payment_method or "").upper() == "CASH")

    # Daily / Weekly / Monthly breakdown (UTC date comparison safely normalized)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=6)
    month_start = today_start - timedelta(days=29)

    def _naive(dt):
        if dt is None:
            return now
        return dt.replace(tzinfo=None) if dt.tzinfo else dt

    daily_orders = [o for o in valid_orders if _naive(o.created_at) >= today_start]
    weekly_orders = [o for o in valid_orders if _naive(o.created_at) >= week_start]
    monthly_orders = [o for o in valid_orders if _naive(o.created_at) >= month_start]

    sales_breakdown = {
        "daily_count": len(daily_orders),
        "daily_gross": sum(o.total for o in daily_orders),
        "daily_paid": sum(o.total for o in daily_orders if (o.payment_status or "Unpaid") == "Paid"),
        "weekly_count": len(weekly_orders),
        "weekly_gross": sum(o.total for o in weekly_orders),
        "weekly_paid": sum(o.total for o in weekly_orders if (o.payment_status or "Unpaid") == "Paid"),
        "monthly_count": len(monthly_orders),
        "monthly_gross": sum(o.total for o in monthly_orders),
        "monthly_paid": sum(o.total for o in monthly_orders if (o.payment_status or "Unpaid") == "Paid"),
    }

    # Customers directory grouped by user_id
    customer_map = {}
    for o in all_orders:
        key = o.user_id
        if key not in customer_map:
            customer_map[key] = {
                "user_id": o.user_id,
                "name": o.customer_name,
                "phone": o.customer_phone,
                "orders_count": 0,
                "delivered_count": 0,
                "gross_total": 0,
                "paid_total": 0,
                "last_order_at": o.created_at,
                "last_location": f"{o.hostel or 'Campus'}{', Room ' + o.room_number if o.room_number else ''}",
            }
        entry = customer_map[key]
        entry["orders_count"] += 1
        if o.status == "Delivered":
            entry["delivered_count"] += 1
        if o.status not in ("Rejected", "Cancelled"):
            entry["gross_total"] += o.total
            if (o.payment_status or "Unpaid") == "Paid":
                entry["paid_total"] += o.total
    customers = sorted(customer_map.values(), key=lambda c: c["last_order_at"], reverse=True)

    # Summary tab filters (date range, payment method, status)
    sum_range = (request.args.get("range") or "all").strip().lower()
    sum_pay = (request.args.get("pay") or "all").strip().lower()
    sum_status = (request.args.get("status") or "all").strip().lower()

    filtered_summary_orders = list(all_orders)
    if sum_range == "today":
        filtered_summary_orders = [o for o in filtered_summary_orders if _naive(o.created_at) >= today_start]
    elif sum_range == "7d":
        filtered_summary_orders = [o for o in filtered_summary_orders if _naive(o.created_at) >= week_start]
    elif sum_range == "30d":
        filtered_summary_orders = [o for o in filtered_summary_orders if _naive(o.created_at) >= month_start]
    else:
        sum_range = "all"

    if sum_pay == "upi":
        filtered_summary_orders = [
            o for o in filtered_summary_orders
            if (o.payment_status or "Unpaid") == "Paid" and (o.payment_method or "").upper() == "UPI"
        ]
    elif sum_pay == "cash":
        filtered_summary_orders = [
            o for o in filtered_summary_orders
            if (o.payment_status or "Unpaid") == "Paid" and (o.payment_method or "").upper() == "CASH"
        ]
    elif sum_pay == "paid":
        filtered_summary_orders = [
            o for o in filtered_summary_orders
            if (o.payment_status or "Unpaid") == "Paid"
        ]
    elif sum_pay == "unpaid":
        filtered_summary_orders = [
            o for o in filtered_summary_orders
            if (o.payment_status or "Unpaid") != "Paid" and o.status not in ("Rejected", "Cancelled")
        ]
    else:
        sum_pay = "all"

    if sum_status == "pending":
        filtered_summary_orders = [o for o in filtered_summary_orders if o.status == "Pending"]
    elif sum_status == "active":
        filtered_summary_orders = [
            o for o in filtered_summary_orders
            if o.status in ("Accepted", "Preparing", "Ready", "Out for Delivery")
        ]
    elif sum_status == "delivered":
        filtered_summary_orders = [o for o in filtered_summary_orders if o.status == "Delivered"]
    elif sum_status == "cancelled":
        filtered_summary_orders = [
            o for o in filtered_summary_orders if o.status in ("Rejected", "Cancelled")
        ]
    else:
        sum_status = "all"

    sum_valid = [o for o in filtered_summary_orders if o.status not in ("Rejected", "Cancelled")]
    sum_paid_orders = [o for o in sum_valid if (o.payment_status or "Unpaid") == "Paid"]
    sum_gross = sum(o.total for o in sum_valid)
    sum_paid_total = sum(o.total for o in sum_paid_orders)
    sum_paid_upi = sum(o.total for o in sum_paid_orders if (o.payment_method or "").upper() == "UPI")
    sum_paid_cash = sum(o.total for o in sum_paid_orders if (o.payment_method or "").upper() == "CASH")
    sum_unpaid_total = sum(o.total for o in sum_valid if (o.payment_status or "Unpaid") != "Paid")
    sum_avg_order = round(sum_gross / len(sum_valid)) if sum_valid else 0

    # Top selling dishes in the filtered set
    dish_map = {}
    for o in sum_valid:
        for it in o.items:
            d = dish_map.setdefault(it.name, {"name": it.name, "qty": 0, "revenue": 0})
            d["qty"] += it.qty
            d["revenue"] += it.price * it.qty
    top_dishes = sorted(dish_map.values(), key=lambda d: (d["qty"], d["revenue"]), reverse=True)[:5]

    summary_stats = {
        "orders_count": len(filtered_summary_orders),
        "valid_count": len(sum_valid),
        "gross": sum_gross,
        "paid": sum_paid_total,
        "paid_upi": sum_paid_upi,
        "paid_cash": sum_paid_cash,
        "unpaid": sum_unpaid_total,
        "avg_order": sum_avg_order,
        "top_dishes": top_dishes,
        "range": sum_range,
        "pay": sum_pay,
        "status": sum_status,
        "has_filter": sum_range != "all" or sum_pay != "all" or sum_status != "all",
    }

    wa_bill_urls = {o.id: build_whatsapp_bill_url(o) for o in all_orders}

    return render_template(
        "owner_dashboard.html",
        user=user,
        shop=shop,
        pending_orders=pending_orders,
        active_orders=active_orders,
        completed_orders=completed_orders,
        cancelled_orders=cancelled_orders,
        all_orders=all_orders,
        total_orders=len(all_orders),
        total_sales=total_sales,
        paid_total=paid_total,
        paid_upi=paid_upi,
        paid_cash=paid_cash,
        sales_breakdown=sales_breakdown,
        summary_stats=summary_stats,
        customers=customers,
        wa_bill_urls=wa_bill_urls,
        active_tab=(request.args.get("tab") or "orders").strip().lower(),
        order_section=(request.args.get("section") or "new").strip().lower(),
    )


@app.route("/owner/pending-count", methods=["GET"])
def owner_pending_count():
    user = get_current_shopowner()
    if not user:
        return jsonify({"ok": False}), 401
    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return jsonify({"ok": False}), 404
    pending_q = Order.query.filter_by(shop_id=shop.id, status="Pending")
    count = pending_q.count()
    latest = pending_q.order_by(Order.id.desc()).first()
    return jsonify({"ok": True, "pending": count, "latest_id": latest.id if latest else 0})


@app.route("/owner/orders/<int:order_id>/mark-paid", methods=["POST"])
def owner_mark_order_paid(order_id):
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))
    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    order = Order.query.filter_by(id=order_id, shop_id=shop.id).first()
    if order:
        action = (request.form.get("action") or "paid").strip().lower()
        if action == "unpaid":
            order.payment_status = "Unpaid"
            order.payment_method = None
            order.paid_at = None
        else:
            method = (request.form.get("method") or "UPI").strip().upper()
            order.payment_status = "Paid"
            order.payment_method = "Cash" if method == "CASH" else "UPI"
            order.paid_at = datetime.now(timezone.utc)
        db.session.commit()

    next_tab = (request.form.get("next_tab") or "orders").strip().lower()
    next_section = (request.form.get("next_section") or "active").strip().lower()
    return redirect(url_for("owner_dashboard", tab=next_tab, section=next_section))


@app.route("/owner/orders/<int:order_id>/bill", methods=["GET"])
def owner_order_bill(order_id):
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))
    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    order = Order.query.filter_by(id=order_id, shop_id=shop.id).first()
    if not order:
        abort(404)
    return render_template(
        "order_bill.html",
        user=user,
        order=order,
        is_owner=True,
        wa_bill_url=build_whatsapp_bill_url(order),
    )


@app.route("/owner/shop/toggle-open", methods=["POST"])
def owner_toggle_open():
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if shop and shop.active:
        shop.is_open = not shop.is_open
        db.session.commit()
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/orders/<int:order_id>/status", methods=["POST"])
def owner_update_order_status(order_id):
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    allowed = {
        "Accepted",
        "Rejected",
        "Preparing",
        "Out for Delivery",
        "Delivered",
        "Cancelled",
    }
    new_status = (request.form.get("status") or "").strip()
    order = Order.query.filter_by(id=order_id, shop_id=shop.id).first()
    if order and new_status in allowed:
        order.status = new_status
        db.session.commit()

    return redirect(url_for("owner_dashboard"))


@app.route("/owner/menu", methods=["GET", "POST"])
def owner_menu():
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    error = None
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        description = (request.form.get("description") or "").strip() or None
        price = request.form.get("price", type=int)
        category = (request.form.get("category") or "Menu").strip() or "Menu"
        tag = (request.form.get("tag") or "").strip() or None
        uploaded_img = save_uploaded_image(request.files.get("image_file"))
        image_url = uploaded_img or (request.form.get("image_url") or "").strip() or None
        is_veg = request.form.get("is_veg") == "1"

        if not name or price is None or price <= 0:
            error = "Please enter a dish name and valid price."
        else:
            db.session.add(
                MenuItem(
                    shop_id=shop.id,
                    name=name,
                    description=description,
                    price=price,
                    is_veg=is_veg,
                    tag=tag,
                    category=category,
                    image_url=image_url,
                    available=True,
                )
            )
            db.session.commit()
            return redirect(url_for("owner_menu"))

    items = MenuItem.query.filter_by(shop_id=shop.id).order_by(MenuItem.category.asc(), MenuItem.id.desc()).all()
    cat_counts = {}
    for it in items:
        c = (it.category or "General").strip() or "General"
        cat_counts[c] = cat_counts.get(c, 0) + 1
    categories = [{"name": k, "count": v} for k, v in sorted(cat_counts.items())]
    return render_template(
        "owner_menu.html",
        user=user,
        shop=shop,
        items=items,
        categories=categories,
        error=error,
    )


@app.route("/owner/menu-photo", methods=["POST"])
def owner_upload_menu_photo():
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    if request.form.get("action") == "remove":
        shop.menu_photo_url = None
        db.session.commit()
    else:
        uploaded = save_uploaded_image(request.files.get("menu_photo_file"))
        url_val = (request.form.get("menu_photo_url") or "").strip() or None
        if uploaded or url_val:
            shop.menu_photo_url = uploaded or url_val
            db.session.commit()

    return redirect(url_for("owner_menu"))


@app.route("/owner/menu/<int:item_id>/edit", methods=["POST"])
def owner_edit_menu_item(item_id):
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    item = MenuItem.query.filter_by(id=item_id, shop_id=shop.id).first()
    if item:
        name = (request.form.get("name") or "").strip()
        price = request.form.get("price", type=int)
        if name and price and price > 0:
            item.name = name
            item.price = price
            item.description = (request.form.get("description") or "").strip() or None
            item.category = (request.form.get("category") or "Menu").strip() or "Menu"
            item.tag = (request.form.get("tag") or "").strip() or None
            uploaded_img = save_uploaded_image(request.files.get("image_file"))
            item.image_url = uploaded_img or (request.form.get("image_url") or "").strip() or None
            item.is_veg = request.form.get("is_veg") == "1"
            db.session.commit()

    return redirect(url_for("owner_menu"))


@app.route("/owner/settings", methods=["GET", "POST"])
def owner_settings():
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    error = None
    success = None

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        username_raw = (request.form.get("username") or "").strip()
        cuisines = (request.form.get("cuisines") or "").strip()
        address = (request.form.get("address") or "").strip()
        phone_raw = (request.form.get("phone") or "").strip()
        whatsapp_raw = (request.form.get("whatsapp") or "").strip()
        phone = normalize_phone_10(phone_raw) if phone_raw else None
        whatsapp = normalize_phone_10(whatsapp_raw) if whatsapp_raw else phone
        delivery_fee = request.form.get("delivery_fee", type=int)
        prep_time = (request.form.get("prep_time") or "20 min").strip() or "20 min"
        opening_hours = (request.form.get("opening_hours") or "08:00–21:30").strip() or "08:00–21:30"
        offer = (request.form.get("offer") or "").strip() or None
        uploaded_img = save_uploaded_image(request.files.get("image_file"))
        image_url = uploaded_img or (request.form.get("image_url") or "").strip() or None

        desired_username = slugify_username(username_raw) if username_raw else shop.username
        conflict = (
            Shop.query.filter(Shop.username == desired_username, Shop.id != shop.id).first()
            if desired_username
            else None
        )

        if not name or not cuisines or not address:
            error = "Shop name, cuisines, and address are required."
        elif phone_raw and not phone:
            error = "Please enter a valid 10-digit shop phone number."
        elif whatsapp_raw and not whatsapp:
            error = "Please enter a valid 10-digit WhatsApp number."
        elif not desired_username:
            error = "Shop username must contain letters or numbers."
        elif conflict:
            error = f"Username '{desired_username}' is already taken. Try another."
        else:
            shop.name = name
            shop.username = desired_username
            shop.cuisines = cuisines
            shop.address = address
            shop.phone = phone
            shop.whatsapp = whatsapp
            shop.delivery_fee = max(0, delivery_fee or 0)
            shop.prep_time = prep_time
            shop.opening_hours = opening_hours
            shop.offer = offer
            shop.image_url = image_url
            db.session.commit()
            success = "Shop settings saved."

    return render_template(
        "owner_settings.html",
        user=user,
        shop=shop,
        error=error,
        success=success,
    )


@app.route("/owner/menu/<int:item_id>/toggle", methods=["POST"])
def owner_toggle_menu_item(item_id):
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    item = MenuItem.query.filter_by(id=item_id, shop_id=shop.id).first()
    if item:
        item.available = not item.available
        db.session.commit()
    return redirect(url_for("owner_menu"))


@app.route("/owner/menu/<int:item_id>/delete", methods=["POST"])
def owner_delete_menu_item(item_id):
    user = get_current_shopowner()
    if not user:
        return redirect(url_for("login"))

    shop = Shop.query.filter_by(owner_id=user.id).first()
    if not shop:
        return redirect(url_for("owner_register_shop"))

    item = MenuItem.query.filter_by(id=item_id, shop_id=shop.id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
    return redirect(url_for("owner_menu"))


def get_current_admin():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user or not user.active or user.role != "admin":
        return None
    return user


def seed_default_admin():
    if User.query.filter_by(role="admin").first():
        return
    default_college = College.query.order_by(College.id.asc()).first()
    if not default_college:
        return
    admin_id = normalize_identifier(os.getenv("ADMIN_IDENTIFIER", "admin@gatebite.local"))
    admin_pw = os.getenv("ADMIN_PASSWORD", "admin123")
    existing = User.query.filter_by(identifier=admin_id).first()
    if existing:
        existing.role = "admin"
        existing.active = True
        db.session.commit()
        return
    db.session.add(
        User(
            name="gatebite Admin",
            identifier=admin_id,
            password_hash=generate_password_hash(admin_pw),
            role="admin",
            college_id=default_college.id,
            active=True,
        )
    )
    db.session.commit()
    print(f"[admin] Created default admin account: {admin_id}")


@app.route("/admin")
def admin_dashboard():
    admin = get_current_admin()
    if not admin:
        return redirect(url_for("login"))

    active_tab = (request.args.get("tab") or "overview").strip().lower()
    q = (request.args.get("q") or "").strip().lower()
    role_filter = (request.args.get("role") or "all").strip().lower()
    status_filter = (request.args.get("status") or "all").strip().lower()
    pay_filter = (request.args.get("pay") or "all").strip().lower()

    all_colleges = College.query.order_by(College.name.asc()).all()
    all_shops = Shop.query.order_by(Shop.id.desc()).all()
    all_users = User.query.order_by(User.created_at.desc()).all()
    all_orders = Order.query.order_by(Order.created_at.desc()).all()

    valid_orders = [o for o in all_orders if o.status not in ("Rejected", "Cancelled")]
    paid_orders = [o for o in valid_orders if (o.payment_status or "Unpaid") == "Paid"]
    stats = {
        "colleges_total": len(all_colleges),
        "colleges_active": sum(1 for c in all_colleges if c.active),
        "shops_total": len(all_shops),
        "shops_active": sum(1 for s in all_shops if s.active),
        "shops_open": sum(1 for s in all_shops if s.active and s.is_open),
        "users_total": len(all_users),
        "students_count": sum(1 for u in all_users if u.role == "student"),
        "owners_count": sum(1 for u in all_users if u.role == "shopowner"),
        "orders_total": len(all_orders),
        "orders_pending": sum(1 for o in all_orders if o.status == "Pending"),
        "gross_total": sum(o.total for o in valid_orders),
        "paid_total": sum(o.total for o in paid_orders),
        "paid_upi": sum(o.total for o in paid_orders if (o.payment_method or "").upper() == "UPI"),
        "paid_cash": sum(o.total for o in paid_orders if (o.payment_method or "").upper() == "CASH"),
    }

    # Filtered views per tab (with college & shop drill-downs for scale)
    college_filter_id = request.args.get("college_id", type=int) or 0
    shop_filter_id = request.args.get("shop_id", type=int) or 0
    shop_state_filter = (request.args.get("state") or "all").strip().lower()
    user_state_filter = (request.args.get("ustate") or "all").strip().lower()
    city_filter = (request.args.get("city") or "").strip().lower()

    # Pre-compute per-shop & per-college order metrics
    shop_order_counts = {}
    shop_gross_map = {}
    college_order_counts = {}
    college_gross_map = {}
    college_shop_counts = {}
    for s in all_shops:
        college_shop_counts[s.college_id] = college_shop_counts.get(s.college_id, 0) + 1
    for o in all_orders:
        shop_order_counts[o.shop_id] = shop_order_counts.get(o.shop_id, 0) + 1
        college_order_counts[o.college_id] = college_order_counts.get(o.college_id, 0) + 1
        if o.status not in ("Rejected", "Cancelled"):
            shop_gross_map[o.shop_id] = shop_gross_map.get(o.shop_id, 0) + o.total
            college_gross_map[o.college_id] = college_gross_map.get(o.college_id, 0) + o.total

    all_cities = sorted({c.city for c in all_colleges if c.city})

    # Shops scoped by college filter (used for the Shop dropdown on Orders tab too)
    filter_shop_options = (
        [s for s in all_shops if s.college_id == college_filter_id]
        if college_filter_id
        else all_shops
    )
    filter_shop_options = sorted(filter_shop_options, key=lambda s: (s.name or "").lower())

    shops_list = all_shops
    if active_tab == "shops":
        if college_filter_id:
            shops_list = [s for s in shops_list if s.college_id == college_filter_id]
        if shop_state_filter == "open":
            shops_list = [s for s in shops_list if s.active and s.is_open]
        elif shop_state_filter == "closed":
            shops_list = [s for s in shops_list if s.active and not s.is_open]
        elif shop_state_filter == "active":
            shops_list = [s for s in shops_list if s.active]
        elif shop_state_filter == "suspended":
            shops_list = [s for s in shops_list if not s.active]
        if q:
            shops_list = [
                s for s in shops_list
                if q in (s.name or "").lower()
                or q in (s.username or "").lower()
                or q in (s.phone or "").lower()
                or q in (s.college.name.lower() if s.college else "")
                or q in (s.cuisines or "").lower()
            ]

    colleges_list = all_colleges
    if active_tab == "colleges":
        if city_filter:
            colleges_list = [c for c in colleges_list if (c.city or "").lower() == city_filter]
        if q:
            colleges_list = [
                c for c in colleges_list
                if q in (c.name or "").lower()
                or q in (c.short_name or "").lower()
                or q in (c.city or "").lower()
            ]

    users_list = all_users
    if active_tab == "users":
        if role_filter in ("student", "shopowner", "admin"):
            users_list = [u for u in users_list if u.role == role_filter]
        if college_filter_id:
            users_list = [u for u in users_list if u.college_id == college_filter_id]
        if user_state_filter == "active":
            users_list = [u for u in users_list if u.active]
        elif user_state_filter == "suspended":
            users_list = [u for u in users_list if not u.active]
        if q:
            users_list = [
                u for u in users_list
                if q in (u.name or "").lower() or q in (u.identifier or "").lower()
            ]

    user_order_counts = {}
    for o in all_orders:
        user_order_counts[o.user_id] = user_order_counts.get(o.user_id, 0) + 1

    orders_list = all_orders
    if active_tab == "orders":
        if college_filter_id:
            orders_list = [o for o in orders_list if o.college_id == college_filter_id]
        if shop_filter_id:
            orders_list = [o for o in orders_list if o.shop_id == shop_filter_id]
        if status_filter == "pending":
            orders_list = [o for o in orders_list if o.status == "Pending"]
        elif status_filter == "active":
            orders_list = [
                o for o in orders_list
                if o.status in ("Accepted", "Preparing", "Ready", "Out for Delivery")
            ]
        elif status_filter == "delivered":
            orders_list = [o for o in orders_list if o.status == "Delivered"]
        elif status_filter == "cancelled":
            orders_list = [o for o in orders_list if o.status in ("Rejected", "Cancelled")]

        if pay_filter == "paid":
            orders_list = [o for o in orders_list if (o.payment_status or "Unpaid") == "Paid"]
        elif pay_filter == "unpaid":
            orders_list = [
                o for o in orders_list
                if (o.payment_status or "Unpaid") != "Paid" and o.status not in ("Rejected", "Cancelled")
            ]
        if q:
            orders_list = [
                o for o in orders_list
                if q in (o.order_number or "").lower()
                or q in (o.customer_name or "").lower()
                or q in (o.customer_phone or "").lower()
                or q in (o.shop.name.lower() if o.shop else "")
            ]

    filtered_valid_orders = [o for o in orders_list if o.status not in ("Rejected", "Cancelled")]
    filtered_orders_summary = {
        "count": len(orders_list),
        "gross": sum(o.total for o in filtered_valid_orders),
        "paid": sum(o.total for o in filtered_valid_orders if (o.payment_status or "Unpaid") == "Paid"),
        "unpaid": sum(o.total for o in filtered_valid_orders if (o.payment_status or "Unpaid") != "Paid"),
    }

    # Top colleges & shops for Overview drill-downs
    top_colleges = sorted(
        [
            {
                "id": c.id,
                "name": c.name,
                "short_name": c.short_name,
                "city": c.city,
                "shops": college_shop_counts.get(c.id, 0),
                "orders": college_order_counts.get(c.id, 0),
                "gross": college_gross_map.get(c.id, 0),
            }
            for c in all_colleges
            if college_shop_counts.get(c.id, 0) > 0 or college_order_counts.get(c.id, 0) > 0
        ],
        key=lambda x: (x["orders"], x["shops"], x["gross"]),
        reverse=True,
    )[:6]

    top_shops = sorted(
        [
            {
                "id": s.id,
                "name": s.name,
                "college_id": s.college_id,
                "college_short": s.college.short_name if s.college else "—",
                "orders": shop_order_counts.get(s.id, 0),
                "gross": shop_gross_map.get(s.id, 0),
                "active": s.active,
                "is_open": s.is_open,
            }
            for s in all_shops
            if shop_order_counts.get(s.id, 0) > 0
        ],
        key=lambda x: (x["orders"], x["gross"]),
        reverse=True,
    )[:6]

    return render_template(
        "admin_dashboard.html",
        admin=admin,
        active_tab=active_tab,
        q=(request.args.get("q") or "").strip(),
        college_filter_id=college_filter_id,
        shop_filter_id=shop_filter_id,
        shop_state_filter=shop_state_filter,
        user_state_filter=user_state_filter,
        city_filter=(request.args.get("city") or "").strip(),
        role_filter=role_filter,
        status_filter=status_filter,
        pay_filter=pay_filter,
        stats=stats,
        all_colleges=all_colleges,
        all_cities=all_cities,
        filter_shop_options=filter_shop_options,
        shops=shops_list,
        shop_order_counts=shop_order_counts,
        shop_gross_map=shop_gross_map,
        colleges=colleges_list,
        college_shop_counts=college_shop_counts,
        college_order_counts=college_order_counts,
        college_gross_map=college_gross_map,
        users=users_list,
        user_order_counts=user_order_counts,
        orders=orders_list,
        filtered_orders_summary=filtered_orders_summary,
        top_colleges=top_colleges,
        top_shops=top_shops,
        recent_orders=all_orders[:6],
        error=request.args.get("error"),
        success=request.args.get("success"),
    )


@app.route("/admin/shops/<int:shop_id>", methods=["GET", "POST"])
def admin_shop_detail(shop_id):
    admin = get_current_admin()
    if not admin:
        return redirect(url_for("login"))

    shop = db.session.get(Shop, shop_id)
    if not shop:
        abort(404)

    all_colleges = College.query.order_by(College.name.asc()).all()
    error = None
    success = request.args.get("success")

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        username_raw = (request.form.get("username") or "").strip()
        college_id = request.form.get("college_id", type=int) or shop.college_id
        cuisines = (request.form.get("cuisines") or "").strip()
        address = (request.form.get("address") or "").strip()
        phone_raw = (request.form.get("phone") or "").strip()
        whatsapp_raw = (request.form.get("whatsapp") or "").strip()
        phone = normalize_phone_10(phone_raw) if phone_raw else None
        whatsapp = normalize_phone_10(whatsapp_raw) if whatsapp_raw else phone
        delivery_fee = request.form.get("delivery_fee", type=int) or 0
        prep_time = (request.form.get("prep_time") or "20 min").strip() or "20 min"
        opening_hours = (request.form.get("opening_hours") or "08:00–21:30").strip() or "08:00–21:30"
        offer = (request.form.get("offer") or "").strip() or None
        is_open = request.form.get("is_open") == "1"
        active = request.form.get("active") == "1"
        suspended_reason = (request.form.get("suspended_reason") or "").strip() or None
        uploaded_img = save_uploaded_image(request.files.get("image_file"))
        image_url = uploaded_img or (request.form.get("image_url") or "").strip() or None

        desired_username = slugify_username(username_raw) if username_raw else shop.username
        conflict = (
            Shop.query.filter(Shop.username == desired_username, Shop.id != shop.id).first()
            if desired_username
            else None
        )

        if not name or not cuisines or not address:
            error = "Shop name, cuisines, and address are required."
        elif phone_raw and not phone:
            error = "Please enter a valid 10-digit phone number."
        elif whatsapp_raw and not whatsapp:
            error = "Please enter a valid 10-digit WhatsApp number."
        elif not desired_username:
            error = "Shop username must contain letters or numbers."
        elif conflict:
            error = f"Username '{desired_username}' is already taken."
        else:
            shop.name = name
            shop.username = desired_username
            shop.college_id = college_id
            shop.cuisines = cuisines
            shop.address = address
            shop.phone = phone
            shop.whatsapp = whatsapp
            shop.delivery_fee = max(0, delivery_fee)
            shop.prep_time = prep_time
            shop.opening_hours = opening_hours
            shop.offer = offer
            if image_url is not None:
                shop.image_url = image_url
            shop.active = active
            shop.is_open = is_open if active else False
            shop.suspended_reason = None if active else (suspended_reason or shop.suspended_reason or "Suspended by admin.")
            db.session.commit()
            success = "Shop details updated."

    active_section = (request.args.get("section") or "orders").strip().lower()
    shop_orders = (
        Order.query.filter_by(shop_id=shop.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    valid_orders = [o for o in shop_orders if o.status not in ("Rejected", "Cancelled")]
    paid_orders = [o for o in valid_orders if (o.payment_status or "Unpaid") == "Paid"]
    shop_stats = {
        "orders_count": len(shop_orders),
        "gross": sum(o.total for o in valid_orders),
        "paid": sum(o.total for o in paid_orders),
        "unpaid": sum(o.total for o in valid_orders if (o.payment_status or "Unpaid") != "Paid"),
        "menu_count": MenuItem.query.filter_by(shop_id=shop.id).count(),
    }
    menu_items = (
        MenuItem.query.filter_by(shop_id=shop.id)
        .order_by(MenuItem.category.asc().nullslast(), MenuItem.name.asc())
        .all()
    )
    owner = db.session.get(User, shop.owner_id) if shop.owner_id else None

    return render_template(
        "admin_shop_detail.html",
        admin=admin,
        shop=shop,
        owner=owner,
        all_colleges=all_colleges,
        shop_stats=shop_stats,
        orders=shop_orders,
        menu_items=menu_items,
        active_section=active_section,
        error=error,
        success=success,
    )


@app.route("/admin/shops/<int:shop_id>/menu/add", methods=["POST"])
def admin_add_shop_menu_item(shop_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    shop = db.session.get(Shop, shop_id)
    if not shop:
        abort(404)
    name = (request.form.get("name") or "").strip()
    price = request.form.get("price", type=int)
    if not name or price is None or price <= 0:
        return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu"))
    uploaded_img = save_uploaded_image(request.files.get("image_file"))
    image_url = uploaded_img or (request.form.get("image_url") or "").strip() or None
    db.session.add(
        MenuItem(
            shop_id=shop.id,
            name=name,
            description=(request.form.get("description") or "").strip() or None,
            price=price,
            category=(request.form.get("category") or "Menu").strip() or "Menu",
            tag=(request.form.get("tag") or "").strip() or None,
            is_veg=(request.form.get("is_veg") or "1") == "1",
            image_url=image_url,
            available=True,
        )
    )
    db.session.commit()
    return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu", success=f"Added {name}."))


@app.route("/admin/shops/<int:shop_id>/menu/<int:item_id>/edit", methods=["POST"])
def admin_edit_shop_menu_item(shop_id, item_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    item = MenuItem.query.filter_by(id=item_id, shop_id=shop_id).first()
    if item:
        name = (request.form.get("name") or "").strip()
        price = request.form.get("price", type=int)
        if name and price and price > 0:
            item.name = name
            item.price = price
            item.category = (request.form.get("category") or "Menu").strip() or "Menu"
            item.description = (request.form.get("description") or "").strip() or None
            item.tag = (request.form.get("tag") or "").strip() or None
            item.is_veg = (request.form.get("is_veg") or "1") == "1"
            uploaded_img = save_uploaded_image(request.files.get("image_file"))
            new_url = uploaded_img or (request.form.get("image_url") or "").strip() or None
            if new_url:
                item.image_url = new_url
            db.session.commit()
    return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu", success="Dish updated."))


@app.route("/admin/shops/<int:shop_id>/menu-photo", methods=["POST"])
def admin_shop_menu_photo(shop_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    shop = db.session.get(Shop, shop_id)
    if shop:
        if request.form.get("remove") == "1":
            shop.menu_photo_url = None
            db.session.commit()
            return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu", success="Menu photo removed."))
        uploaded_img = save_uploaded_image(request.files.get("menu_photo_file"))
        url = uploaded_img or (request.form.get("menu_photo_url") or "").strip() or None
        if url:
            shop.menu_photo_url = url
            db.session.commit()
            return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu", success="Menu photo updated."))
    return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu"))


@app.route("/admin/shops/<int:shop_id>/orders/<int:order_id>/update", methods=["POST"])
def admin_update_shop_order(shop_id, order_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    order = Order.query.filter_by(id=order_id, shop_id=shop_id).first()
    if order:
        new_status = (request.form.get("status") or "").strip()
        allowed = {"Pending", "Accepted", "Preparing", "Out for Delivery", "Delivered", "Rejected", "Cancelled"}
        if new_status in allowed:
            order.status = new_status
        pay_action = (request.form.get("payment") or "").strip().lower()
        if pay_action == "upi":
            order.payment_status = "Paid"
            order.payment_method = "UPI"
            order.paid_at = datetime.now(timezone.utc)
        elif pay_action == "cash":
            order.payment_status = "Paid"
            order.payment_method = "Cash"
            order.paid_at = datetime.now(timezone.utc)
        elif pay_action == "unpaid":
            order.payment_status = "Unpaid"
            order.payment_method = None
            order.paid_at = None
        db.session.commit()
    return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="orders", success="Order updated."))


@app.route("/admin/shops/<int:shop_id>/menu/<int:item_id>/toggle", methods=["POST"])
def admin_toggle_shop_menu_item(shop_id, item_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    item = MenuItem.query.filter_by(id=item_id, shop_id=shop_id).first()
    if item:
        item.available = not item.available
        db.session.commit()
    return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu", success="Menu item updated."))


@app.route("/admin/shops/<int:shop_id>/menu/<int:item_id>/delete", methods=["POST"])
def admin_delete_shop_menu_item(shop_id, item_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    item = MenuItem.query.filter_by(id=item_id, shop_id=shop_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
    return redirect(url_for("admin_shop_detail", shop_id=shop_id, section="menu", success="Menu item deleted."))


@app.route("/admin/shops/<int:shop_id>/toggle-active", methods=["POST"])
def admin_toggle_shop(shop_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    shop = db.session.get(Shop, shop_id)
    if shop:
        if shop.active:
            shop.active = False
            shop.is_open = False
            shop.suspended_reason = (request.form.get("reason") or "").strip() or "Suspended by admin."
        else:
            shop.active = True
            shop.suspended_reason = None
        db.session.commit()
    return redirect(
        url_for(
            "admin_dashboard",
            tab="shops",
            college_id=request.form.get("college_id") or None,
            state=request.form.get("state") or "all",
            q=request.form.get("q", ""),
        )
    )


@app.route("/admin/colleges", methods=["POST"])
def admin_add_college():
    if not get_current_admin():
        return redirect(url_for("login"))
    name = (request.form.get("name") or "").strip()
    short_name = (request.form.get("short_name") or "").strip()
    city = (request.form.get("city") or "").strip()
    address = (request.form.get("address") or "").strip()
    if not name or not short_name or not city or not address:
        return redirect(url_for("admin_dashboard", tab="colleges", error="Please fill all college fields."))
    if College.query.filter(db.func.lower(College.name) == name.lower()).first():
        return redirect(url_for("admin_dashboard", tab="colleges", error="A college with this name already exists."))
    db.session.add(
        College(name=name, short_name=short_name, city=city, address=address, active=True)
    )
    db.session.commit()
    return redirect(url_for("admin_dashboard", tab="colleges", success=f"Added {name}."))


@app.route("/admin/colleges/<int:college_id>/toggle-active", methods=["POST"])
def admin_toggle_college(college_id):
    if not get_current_admin():
        return redirect(url_for("login"))
    college = db.session.get(College, college_id)
    if college:
        college.active = not college.active
        db.session.commit()
    return redirect(url_for("admin_dashboard", tab="colleges", q=request.form.get("q", "")))


@app.route("/admin/users/<int:user_id>/toggle-active", methods=["POST"])
def admin_toggle_user(user_id):
    admin = get_current_admin()
    if not admin:
        return redirect(url_for("login"))
    target = db.session.get(User, user_id)
    if target and target.id != admin.id:
        if target.active:
            target.active = False
            target.suspended_reason = (request.form.get("reason") or "").strip() or "Suspended by admin."
        else:
            target.active = True
            target.suspended_reason = None
        db.session.commit()
    return redirect(
        url_for(
            "admin_dashboard",
            tab="users",
            role=request.form.get("role", "all"),
            q=request.form.get("q", ""),
        )
    )


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
def init_db():
    with app.app_context():
        db.create_all()
        # Ensure new columns exist on existing PostgreSQL tables
        for stmt in (
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS hostel VARCHAR(120)",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS room_number VARCHAR(40)",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS landmark VARCHAR(160)",
            "ALTER TABLE shops ADD COLUMN IF NOT EXISTS owner_id INTEGER UNIQUE REFERENCES users(id)",
            "ALTER TABLE shops ADD COLUMN IF NOT EXISTS opening_hours VARCHAR(60) DEFAULT '08:00–21:30'",
            "ALTER TABLE shops ADD COLUMN IF NOT EXISTS username VARCHAR(80)",
            "ALTER TABLE shops ADD COLUMN IF NOT EXISTS menu_photo_url VARCHAR(500)",
            "ALTER TABLE shops ADD COLUMN IF NOT EXISTS phone VARCHAR(20)",
            "ALTER TABLE shops ADD COLUMN IF NOT EXISTS whatsapp VARCHAR(20)",
            "ALTER TABLE shops ADD COLUMN IF NOT EXISTS suspended_reason VARCHAR(300)",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS suspended_reason VARCHAR(300)",
            "ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_status VARCHAR(20) NOT NULL DEFAULT 'Unpaid'",
            "ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_method VARCHAR(20)",
            "ALTER TABLE orders ADD COLUMN IF NOT EXISTS paid_at TIMESTAMP",
            "CREATE UNIQUE INDEX IF NOT EXISTS ix_shops_username ON shops (username)",
            "UPDATE users SET role = 'shopowner' WHERE role = 'owner'",
        ):
            db.session.execute(db.text(stmt))
        db.session.commit()
        seed_colleges()
        seed_default_admin()
        seed_shops()
        backfill_shop_usernames()
        seed_menu_items()


if __name__ == "__main__":
    init_db()
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    port = int(os.getenv("PORT", "5001"))
    app.run(host="0.0.0.0", debug=debug_mode, port=port)
