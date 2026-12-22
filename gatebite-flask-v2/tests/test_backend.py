"""Persistent backend integration tests for gatebite-flask-v2.

Run with:
    python tests/test_backend.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app as a  # noqa: E402
from werkzeug.security import generate_password_hash  # noqa: E402


def run_tests():
    passed = 0
    failed = []

    def check(name, cond, detail=""):
        nonlocal passed
        if cond:
            passed += 1
            print(f"  [PASS] {name}")
        else:
            failed.append((name, detail))
            print(f"  [FAIL] {name} -> {detail}")

    with a.app.app_context():
        client = a.app.test_client()

        # Health, favicon, and branded 404
        r = client.get("/health")
        check("GET /health == 200 ok", r.status_code == 200 and (r.get_json() or {}).get("status") == "ok", f"{r.status_code}")

        r = client.get("/favicon.ico")
        check("GET /favicon.ico == 200 SVG", r.status_code == 200 and "svg" in (r.content_type or ""), f"{r.status_code} {r.content_type}")

        r = client.get("/this-page-does-not-exist-xyz")
        check("GET unknown route renders branded 404", r.status_code == 404 and b"Page not found" in r.data, f"{r.status_code}")

        # Public routes
        for path in ("/", "/shops?college_id=32", "/shop/rolls-nation", "/cart", "/login", "/signup"):
            r = client.get(path)
            check(f"GET {path} == 200", r.status_code == 200, f"got {r.status_code}")

        r = client.get("/shop/2")
        check("GET /shop/2 redirects 301 to username", r.status_code == 301 and "/shop/rolls-nation" in (r.headers.get("Location") or ""), f"{r.status_code}")

        # Guest protection
        for path in ("/profile", "/orders", "/owner/dashboard", "/owner/menu", "/owner/settings", "/admin", "/admin/shops/1"):
            r = client.get(path)
            check(f"Guest GET {path} redirects to /login", r.status_code == 302 and "/login" in (r.headers.get("Location") or ""), f"{r.status_code}")

        # Isolated temporary student + order lifecycle
        college = a.College.query.filter_by(active=True).first()
        shop = a.Shop.query.filter_by(username="rolls-nation").first()
        item = a.MenuItem.query.filter_by(shop_id=shop.id, available=True).first()
        tmp_id = "autotest_student@example.com"

        old = a.User.query.filter_by(identifier=tmp_id).first()
        if old:
            for o in a.Order.query.filter_by(user_id=old.id).all():
                a.db.session.delete(o)
            a.UserAddress.query.filter_by(user_id=old.id).delete()
            a.db.session.delete(old)
            a.db.session.commit()

        temp_user = a.User(
            name="Auto Test Student",
            identifier=tmp_id,
            password_hash=generate_password_hash("testpass123"),
            role="student",
            college_id=college.id,
            active=True,
        )
        a.db.session.add(temp_user)
        a.db.session.commit()

        created_order_id = None
        try:
            # Student login
            r = client.post("/login", data={"identifier": tmp_id, "password": "testpass123"})
            check("Student login redirects to /shops", r.status_code == 302 and "/shops" in (r.headers.get("Location") or ""), f"{r.status_code}")

            # Phone validation
            r = client.post("/orders", json={"shop_id": shop.id, "items": [{"id": item.id, "qty": 1}], "phone": ""})
            check("POST /orders rejects empty phone", r.status_code == 400, f"{r.status_code}")
            r = client.post("/orders", json={"shop_id": shop.id, "items": [{"id": item.id, "qty": 1}], "phone": "1234"})
            check("POST /orders rejects short phone", r.status_code == 400, f"{r.status_code}")

            # Valid order + bill + cancel
            r = client.post("/orders", json={
                "shop_id": shop.id,
                "items": [{"id": item.id, "qty": 1}],
                "phone": "9876543210",
                "hostel": "Block B",
                "room_number": "204",
            })
            data = r.get_json() or {}
            check("POST /orders valid creates order", r.status_code == 200 and data.get("ok") is True, f"{r.status_code} {data}")
            order_obj = a.Order.query.filter_by(order_number=data.get("order_number")).first()
            created_order_id = order_obj.id if order_obj else None

            if created_order_id:
                r = client.get(f"/orders/{created_order_id}/bill")
                check("Student printable bill == 200", r.status_code == 200 and b"9876543210" in r.data, f"{r.status_code}")
                r = client.post(f"/orders/{created_order_id}/cancel")
                a.db.session.expire_all()
                check("Student cancel sets Pending -> Cancelled", a.db.session.get(a.Order, created_order_id).status == "Cancelled")

            # Student blocked from admin
            r = client.get("/admin")
            check("Student blocked from /admin", r.status_code == 302 and "/login" in (r.headers.get("Location") or ""))
            client.get("/logout")

            # Admin login, tabs, suspend reason, reactivate, and order update
            admin_id = os.getenv("ADMIN_IDENTIFIER", "admin@gatebite.local")
            admin_pw = os.getenv("ADMIN_PASSWORD", "admin123")
            r = client.post("/login", data={"identifier": admin_id, "password": admin_pw})
            check("Admin login redirects to /admin", r.status_code == 302 and "/admin" in (r.headers.get("Location") or ""))

            for path in (
                "/admin?tab=overview",
                "/admin?tab=colleges",
                f"/admin?tab=shops&college_id={shop.college_id}",
                f"/admin?tab=orders&college_id={shop.college_id}&shop_id={shop.id}",
                "/admin?tab=users",
                f"/admin/shops/{shop.id}?section=orders",
                f"/admin/shops/{shop.id}?section=menu",
                f"/admin/shops/{shop.id}?section=details",
            ):
                r = client.get(path)
                check(f"Admin GET {path} == 200", r.status_code == 200, f"{r.status_code}")

            # Suspend user with reason -> check suspended page -> reactivate
            client.post(f"/admin/users/{temp_user.id}/toggle-active", data={"reason": "Policy review test"})
            a.db.session.expire_all()
            check("Admin suspend sets active=False + reason", not a.db.session.get(a.User, temp_user.id).active)

            client.get("/logout")
            r = client.post("/login", data={"identifier": tmp_id, "password": "testpass123"})
            check("Suspended login shows reason + Contact Admin", r.status_code == 200 and b"Policy review test" in r.data and b"Contact Admin" in r.data)

            client.post("/login", data={"identifier": admin_id, "password": admin_pw})
            client.post(f"/admin/users/{temp_user.id}/toggle-active")
            a.db.session.expire_all()
            u_react = a.db.session.get(a.User, temp_user.id)
            check("Admin reactivate clears suspended_reason", u_react.active and u_react.suspended_reason is None)

            if created_order_id:
                client.post(f"/admin/shops/{shop.id}/orders/{created_order_id}/update", data={"status": "Accepted", "payment": "upi"})
                a.db.session.expire_all()
                o_upd = a.db.session.get(a.Order, created_order_id)
                check("Admin order update sets status & payment", o_upd.status == "Accepted" and o_upd.payment_status == "Paid" and o_upd.payment_method == "UPI")

        finally:
            if created_order_id:
                o = a.db.session.get(a.Order, created_order_id)
                if o:
                    a.db.session.delete(o)
            a.UserAddress.query.filter_by(user_id=temp_user.id).delete()
            u = a.db.session.get(a.User, temp_user.id)
            if u:
                a.db.session.delete(u)
            a.db.session.commit()

    print(f"\n=== BACKEND SUITE: {passed} passed, {len(failed)} failed ===")
    if failed:
        for n, d in failed:
            print(f"  FAILED: {n} -> {d}")
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
