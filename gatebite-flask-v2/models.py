from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class College(db.Model):
    __tablename__ = "colleges"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False, unique=True)
    short_name = db.Column(db.String(60), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    logo_url = db.Column(db.String(500), nullable=True)
    active = db.Column(db.Boolean, nullable=False, default=True)

    shops = db.relationship("Shop", back_populates="college", lazy=True)


class Shop(db.Model):
    __tablename__ = "shops"

    id = db.Column(db.Integer, primary_key=True)
    college_id = db.Column(
        db.Integer,
        db.ForeignKey("colleges.id"),
        nullable=False,
        index=True,
    )
    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True,
        unique=True,
        index=True,
    )
    username = db.Column(db.String(80), nullable=True, unique=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    cuisines = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    whatsapp = db.Column(db.String(20), nullable=True)
    image_url = db.Column(db.String(500), nullable=True)
    menu_photo_url = db.Column(db.String(500), nullable=True)
    rating = db.Column(db.Float, nullable=False, default=4.0)
    delivery_fee = db.Column(db.Integer, nullable=False, default=0)
    prep_time = db.Column(db.String(40), nullable=False, default="20 min")
    offer = db.Column(db.String(120), nullable=True)
    opening_hours = db.Column(db.String(60), nullable=True, default="08:00–21:30")
    is_open = db.Column(db.Boolean, nullable=False, default=True)
    active = db.Column(db.Boolean, nullable=False, default=True)
    suspended_reason = db.Column(db.String(300), nullable=True)

    college = db.relationship("College", back_populates="shops")
    menu_items = db.relationship("MenuItem", back_populates="shop", lazy=True)


class MenuItem(db.Model):
    __tablename__ = "menu_items"

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(
        db.Integer,
        db.ForeignKey("shops.id"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(140), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Integer, nullable=False)
    is_veg = db.Column(db.Boolean, nullable=False, default=True)
    tag = db.Column(db.String(40), nullable=True)
    category = db.Column(db.String(40), nullable=True)
    image_url = db.Column(db.String(500), nullable=True)
    available = db.Column(db.Boolean, nullable=False, default=True)

    shop = db.relationship("Shop", back_populates="menu_items")


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    identifier = db.Column(db.String(160), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # student | shopowner | admin
    college_id = db.Column(
        db.Integer,
        db.ForeignKey("colleges.id"),
        nullable=False,
        index=True,
    )
    hostel = db.Column(db.String(120), nullable=True)
    room_number = db.Column(db.String(40), nullable=True)
    landmark = db.Column(db.String(160), nullable=True)
    active = db.Column(db.Boolean, nullable=False, default=True)
    suspended_reason = db.Column(db.String(300), nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    # Verification fields
    email_verified = db.Column(db.Boolean, nullable=False, default=False)
    phone_verified = db.Column(db.Boolean, nullable=False, default=False)
    email_verification_token = db.Column(db.String(100), nullable=True, unique=True, index=True)
    phone_verification_code = db.Column(db.String(6), nullable=True)
    verification_code_expires = db.Column(db.DateTime, nullable=True)
    # Security fields
    last_login = db.Column(db.DateTime, nullable=True)
    failed_login_attempts = db.Column(db.Integer, nullable=False, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)
    # Password reset
    password_reset_token = db.Column(db.String(100), nullable=True, unique=True, index=True)
    password_reset_expires = db.Column(db.DateTime, nullable=True)
    # 2FA fields
    totp_secret = db.Column(db.String(32), nullable=True)
    totp_enabled = db.Column(db.Boolean, nullable=False, default=False)
    backup_codes = db.Column(db.Text, nullable=True)  # JSON array of backup codes

    college = db.relationship("College", backref=db.backref("users", lazy=True))


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(40), nullable=False, unique=True, index=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    shop_id = db.Column(
        db.Integer,
        db.ForeignKey("shops.id"),
        nullable=False,
        index=True,
    )
    college_id = db.Column(
        db.Integer,
        db.ForeignKey("colleges.id"),
        nullable=False,
        index=True,
    )
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(160), nullable=False)
    hostel = db.Column(db.String(120), nullable=True)
    room_number = db.Column(db.String(40), nullable=True)
    landmark = db.Column(db.String(160), nullable=True)
    subtotal = db.Column(db.Integer, nullable=False)
    delivery_fee = db.Column(db.Integer, nullable=False, default=0)
    total = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Pending", index=True)
    payment_status = db.Column(db.String(20), nullable=False, default="Unpaid")
    payment_method = db.Column(db.String(20), nullable=True)  # UPI | Cash
    paid_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    user = db.relationship("User", backref=db.backref("orders", lazy=True))
    shop = db.relationship("Shop", backref=db.backref("orders", lazy=True))
    college = db.relationship("College", backref=db.backref("orders", lazy=True))
    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy=True,
    )


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )
    menu_item_id = db.Column(
        db.Integer,
        db.ForeignKey("menu_items.id"),
        nullable=True,
    )
    name = db.Column(db.String(140), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    qty = db.Column(db.Integer, nullable=False, default=1)

    order = db.relationship("Order", back_populates="items")


class UserAddress(db.Model):
    __tablename__ = "user_addresses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    label = db.Column(db.String(40), nullable=False, default="Hostel")
    hostel = db.Column(db.String(120), nullable=False)
    room_number = db.Column(db.String(40), nullable=True)
    landmark = db.Column(db.String(160), nullable=True)
    is_default = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    user = db.relationship(
        "User",
        backref=db.backref("addresses", lazy=True, cascade="all, delete-orphan"),
    )
