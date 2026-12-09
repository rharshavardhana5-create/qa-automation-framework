"""ShopLite: a tiny demo web shop that is the system under test (SUT).

It has a UI (login, products, cart, checkout) and a REST API.
Five realistic defects are seeded on purpose (BUG-001 to BUG-005) so the test suite has something to find.
Set SHOPLITE_DEFECTS=0 to switch the defects off and see every test go green.
"""
import itertools
import os
import secrets
from collections import defaultdict
from functools import wraps

from flask import Flask, jsonify, redirect, render_template_string, request, session

DEFECTS = os.environ.get("SHOPLITE_DEFECTS", "1") == "1"
USERS = {"standard_user": "secret123", "locked_user": "secret123"}
LOCKED = {"locked_user"}
PRODUCTS = {
    1: {"id": 1, "name": "Trail Backpack", "price": 29.99},
    2: {"id": 2, "name": "Bike Light", "price": 9.99},
    3: {"id": 3, "name": "Logo T-Shirt", "price": 15.99},
    4: {"id": 4, "name": "Fleece Jacket", "price": 49.99},
}
CARTS = defaultdict(dict)      # username -> {product_id: qty}
TOKENS = {}                    # api token -> username
ORDERS = itertools.count(10001)

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>ShopLite</title>
<style>body{font:16px system-ui;margin:0;background:#f5f6fa}header{background:#1f2937;color:#fff;padding:14px 24px;display:flex;gap:20px;align-items:center}
header a{color:#fff}main{max-width:760px;margin:24px auto;padding:0 16px}.card{background:#fff;border-radius:10px;padding:16px;margin:10px 0;display:flex;justify-content:space-between;align-items:center}
button,.btn{background:#2563eb;color:#fff;border:0;border-radius:6px;padding:8px 14px;cursor:pointer;text-decoration:none}input{padding:8px;margin:4px 0;width:100%;box-sizing:border-box}
.error{background:#fee2e2;color:#991b1b;padding:10px;border-radius:6px;margin:10px 0}.badge{background:#ef4444;border-radius:999px;padding:2px 8px;font-size:13px}</style></head><body>
<header><strong>ShopLite</strong>{% if user %}<a data-test="products-link" href="/products">Products</a>
<a data-test="cart-link" href="/cart">Cart{% if count %} <span class="badge" data-test="cart-badge">{{ count }}</span>{% endif %}</a>
<a data-test="logout" href="/logout">Logout</a>{% endif %}</header><main>{{ body|safe }}</main></body></html>"""


def render(body_tpl, **ctx):
    body = render_template_string(body_tpl, **ctx)
    user = session.get("user")
    count = sum(CARTS[user].values()) if user else 0
    return render_template_string(PAGE, body=body, user=user, count=count)


def cart_lines(user):
    return [{"product_id": pid, "name": PRODUCTS[pid]["name"], "price": PRODUCTS[pid]["price"], "qty": q}
            for pid, q in CARTS[user].items()]


def cart_total(lines):
    if DEFECTS:                                   # BUG-001: quantity is ignored in the API total
        return round(sum(l["price"] for l in lines), 2)
    return round(sum(l["price"] * l["qty"] for l in lines), 2)


def create_app():
    app = Flask(__name__)
    app.secret_key = "shoplite-demo-secret"

    def ui_login_required(fn):
        @wraps(fn)
        def wrapper(*a, **k):
            if "user" not in session:
                return redirect("/login")
            return fn(*a, **k)
        return wrapper

    def api_auth(fn):
        @wraps(fn)
        def wrapper(*a, **k):
            token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            if token not in TOKENS:
                return jsonify(error="Unauthorized"), 401
            return fn(TOKENS[token], *a, **k)
        return wrapper

    # ---------------- UI ----------------
    @app.route("/")
    def index():
        return redirect("/products" if "user" in session else "/login")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            u, p = request.form.get("username", ""), request.form.get("password", "")
            if not u:
                error = "Username is required"
            elif not p:
                error = "Password is required"
            elif u in LOCKED and USERS.get(u) == p:
                error = "This account is locked."
            elif USERS.get(u) != p:
                error = "Invalid username or password"
            else:
                session["user"] = u
                return redirect("/products")
        return render("""<h2>Login</h2>{% if error %}<div class="error" data-test="error">{{ error }}</div>{% endif %}
<form method="post"><input data-test="username" name="username" placeholder="Username">
<input data-test="password" name="password" type="password" placeholder="Password">
<button data-test="login-button">Login</button></form>""", error=error)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect("/login")

    @app.route("/products")
    @ui_login_required
    def products():
        return render("""<h2>Products</h2><div data-test="product-list">{% for p in products %}
<div class="card" data-test="product-{{ p.id }}"><span><span data-test="name-{{ p.id }}">{{ p.name }}</span> -
<span class="price" data-test="price-{{ p.id }}">${{ '%.2f' % p.price }}</span></span>
<form method="post" action="/cart/add/{{ p.id }}"><button data-test="add-{{ p.id }}">Add to cart</button></form></div>{% endfor %}</div>""",
                      products=PRODUCTS.values())

    @app.post("/cart/add/<int:pid>")
    @ui_login_required
    def cart_add(pid):
        if pid in PRODUCTS:
            CARTS[session["user"]][pid] = CARTS[session["user"]].get(pid, 0) + 1
        return redirect("/products")

    @app.post("/cart/remove/<int:pid>")
    @ui_login_required
    def cart_remove(pid):
        CARTS[session["user"]].pop(pid, None)
        return redirect("/cart")

    @app.route("/cart")
    @ui_login_required
    def cart():
        lines = cart_lines(session["user"])
        total = round(sum(l["price"] * l["qty"] for l in lines), 2)   # the UI total is correct
        return render("""<h2>Your cart</h2>{% if not lines %}<p data-test="empty-cart">Your cart is empty.</p>{% endif %}
{% for l in lines %}<div class="card" data-test="cart-item"><span><span data-test="cart-name">{{ l.name }}</span> x
<span data-test="cart-qty">{{ l.qty }}</span></span>
<form method="post" action="/cart/remove/{{ l.product_id }}"><button data-test="remove-{{ l.product_id }}">Remove</button></form></div>{% endfor %}
{% if lines %}<p>Total: <strong data-test="cart-total">${{ '%.2f' % total }}</strong></p>
<a class="btn" data-test="checkout" href="/checkout">Checkout</a>{% endif %}""", lines=lines, total=total)

    @app.route("/checkout", methods=["GET", "POST"])
    @ui_login_required
    def checkout():
        error = None
        if request.method == "POST":
            name, post = request.form.get("name", "").strip(), request.form.get("postcode", "").strip()
            if not name:
                error = "Name is required"
            elif not post and not DEFECTS:            # BUG-004: postcode is not validated
                error = "Postcode is required"
            else:
                CARTS[session["user"]].clear()
                session["order"] = next(ORDERS)
                return redirect("/confirmation")
        return render("""<h2>Checkout</h2>{% if error %}<div class="error" data-test="error">{{ error }}</div>{% endif %}
<form method="post"><input data-test="name" name="name" placeholder="Full name">
<input data-test="postcode" name="postcode" placeholder="Postcode"><button data-test="place-order">Place order</button></form>""", error=error)

    @app.route("/confirmation")
    @ui_login_required
    def confirmation():
        return render("""<h2 data-test="confirmation">Thank you for your order!</h2><p data-test="order-number">Order #{{ n }}</p>""",
                      n=session.get("order", 0))

    # ---------------- REST API ----------------
    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/api/login")
    def api_login():
        data = request.get_json(silent=True) or {}
        u, p = data.get("username"), data.get("password")
        if not u or not p:
            return jsonify(error="username and password are required"), 400
        if u in LOCKED and USERS.get(u) == p:
            return jsonify(error="Account locked"), 423
        if u not in USERS:
            return jsonify(error="User not found" if DEFECTS else "Invalid credentials"), 401     # BUG-002
        if USERS[u] != p:
            return jsonify(error="Wrong password" if DEFECTS else "Invalid credentials"), 401
        token = secrets.token_hex(16)
        TOKENS[token] = u
        return jsonify(token=token)

    @app.get("/api/products")
    @api_auth
    def api_products(user):
        return jsonify(list(PRODUCTS.values()))

    @app.get("/api/products/<int:pid>")
    @api_auth
    def api_product(user, pid):
        if pid not in PRODUCTS:
            return (jsonify({}), 200) if DEFECTS else (jsonify(error="Not found"), 404)           # BUG-005
        return jsonify(PRODUCTS[pid])

    @app.post("/api/cart")
    @api_auth
    def api_cart_add(user):
        data = request.get_json(silent=True) or {}
        pid, qty = data.get("product_id"), data.get("qty", 1)
        if pid not in PRODUCTS:
            return jsonify(error="Unknown product"), 404
        if not isinstance(qty, int) or (qty < 1 and not DEFECTS):                                 # BUG-003
            return jsonify(error="qty must be a positive integer"), 400
        CARTS[user][pid] = CARTS[user].get(pid, 0) + qty
        return jsonify(product_id=pid, qty=CARTS[user][pid]), 201

    @app.get("/api/cart")
    @api_auth
    def api_cart(user):
        lines = cart_lines(user)
        return jsonify(items=lines, total=cart_total(lines))

    @app.delete("/api/cart/<int:pid>")
    @api_auth
    def api_cart_delete(user, pid):
        if pid not in CARTS[user]:
            return jsonify(error="Not in cart"), 404
        del CARTS[user][pid]
        return "", 204

    @app.post("/api/_reset")
    def reset():                                   # test helper: clears carts between tests
        CARTS.clear()
        return "", 204

    return app


if __name__ == "__main__":
    print(f"ShopLite running on http://127.0.0.1:5000  (defects {'ON' if DEFECTS else 'OFF'})")
    create_app().run(port=5000)
