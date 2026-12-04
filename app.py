
from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, session, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path
from decimal import Decimal
from functools import wraps
import sqlite3
import uuid
import secrets
import os


# --------------------------------------------------
# FreshCart configuration
# --------------------------------------------------

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "freshcart.db"

INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)

SECRET_FILE = INSTANCE_DIR / "secret_key.txt"
ADMIN_FILE = INSTANCE_DIR / "admin_email.txt"

IS_PRODUCTION = (
    os.environ.get("FRESHCART_PRODUCTION") == "1"
)

# Keep the Flask secret key private
if not SECRET_FILE.exists():
    SECRET_FILE.write_text(secrets.token_hex(32))
    SECRET_FILE.chmod(0o600)

app.secret_key = SECRET_FILE.read_text().strip()

if not app.secret_key:
    raise RuntimeError("Flask secret key is missing.")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = IS_PRODUCTION
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024


# --------------------------------------------------
# Security headers
# --------------------------------------------------

@app.after_request
def add_security_headers(response):

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = (
        "strict-origin-when-cross-origin"
    )

    if (
        session.get("customer_id")
        or request.path.startswith("/admin/")
        or request.path == "/my-orders"
        or request.path in ["/login", "/register"]
    ):
        response.headers["Cache-Control"] = "no-store, private"

    return response


# --------------------------------------------------
# Grocery product catalogue
# --------------------------------------------------

sample_products = [
    (1, "Red Apples", "Fruits", 3.99),
    (2, "Bananas", "Fruits", 1.99),
    (3, "Oranges", "Fruits", 4.49),
    (4, "Strawberries", "Fruits", 5.99),
    (5, "Grapes", "Fruits", 4.99),
    (6, "Mangoes", "Fruits", 2.49),

    (7, "Carrots", "Vegetables", 2.49),
    (8, "Broccoli", "Vegetables", 2.99),
    (9, "Potatoes", "Vegetables", 3.99),
    (10, "Tomatoes", "Vegetables", 3.49),
    (11, "Onions", "Vegetables", 2.99),
    (12, "Spinach", "Vegetables", 3.49),

    (13, "Whole Milk", "Dairy & Eggs", 4.25),
    (14, "Cheddar Cheese", "Dairy & Eggs", 5.99),
    (15, "Greek Yogurt", "Dairy & Eggs", 4.49),
    (16, "Butter", "Dairy & Eggs", 5.49),
    (17, "Large Eggs", "Dairy & Eggs", 4.29),
    (18, "Whipping Cream", "Dairy & Eggs", 3.99),

    (19, "Whole Wheat Bread", "Bakery", 3.49),
    (20, "Croissants", "Bakery", 4.99),
    (21, "Bagels", "Bakery", 3.99),
    (22, "Blueberry Muffins", "Bakery", 5.49),
    (23, "French Baguette", "Bakery", 2.99),
    (24, "Chocolate Cookies", "Bakery", 4.49),

    (25, "Potato Chips", "Snacks", 2.99),
    (26, "Popcorn", "Snacks", 3.49),
    (27, "Milk Chocolate", "Snacks", 2.49),
    (28, "Granola Bars", "Snacks", 4.99),
    (29, "Salted Crackers", "Snacks", 3.29),
    (30, "Pretzels", "Snacks", 2.99),

    (31, "Orange Juice", "Beverages", 4.99),
    (32, "Apple Juice", "Beverages", 3.99),
    (33, "Bottled Water", "Beverages", 2.99),
    (34, "Cola", "Beverages", 2.49),
    (35, "Iced Tea", "Beverages", 3.49),
    (36, "Ground Coffee", "Beverages", 8.99),

    (37, "Frozen Pizza", "Frozen Foods", 7.99),
    (38, "French Fries", "Frozen Foods", 4.49),
    (39, "Vanilla Ice Cream", "Frozen Foods", 5.99),
    (40, "Mixed Vegetables", "Frozen Foods", 3.99),
    (41, "Frozen Berries", "Frozen Foods", 6.99),
    (42, "Frozen Dumplings", "Frozen Foods", 7.49),

    (43, "Dish Soap", "Household Essentials", 3.99),
    (44, "Laundry Detergent", "Household Essentials", 11.99),
    (45, "Paper Towels", "Household Essentials", 6.99),
    (46, "Facial Tissues", "Household Essentials", 3.49),
    (47, "Trash Bags", "Household Essentials", 7.99),
    (48, "Hand Soap", "Household Essentials", 3.29)
]


category_descriptions = {
    "Fruits": "Fresh fruit for everyday meals and snacks.",
    "Vegetables": "A grocery item for preparing everyday meals.",
    "Dairy & Eggs": "A dairy or egg product for everyday cooking.",
    "Bakery": "A bakery item for breakfast or snacks.",
    "Snacks": "A convenient snack to enjoy during the day.",
    "Beverages": "A drink to enjoy with meals or snacks.",
    "Frozen Foods": "A frozen grocery item for convenient meals.",
    "Household Essentials": "A useful product for everyday household needs."
}


# --------------------------------------------------
# SQLite database
# --------------------------------------------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def setup_database():

    with get_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                delivery_address TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Placed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                customer_id TEXT,
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                FOREIGN KEY (order_id)
                    REFERENCES orders(order_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                description TEXT NOT NULL,
                stock_quantity INTEGER NOT NULL DEFAULT 99
            )
        """)

        # Maintain support for older order tables
        columns = conn.execute(
            "PRAGMA table_info(orders)"
        ).fetchall()

        column_names = [
            column["name"] for column in columns
        ]

        if "customer_id" not in column_names:
            conn.execute("""
                ALTER TABLE orders
                ADD COLUMN customer_id TEXT
                REFERENCES customers(customer_id)
            """)

        # Add missing products without overwriting saved records
        for product_id, name, category, price in sample_products:

            description = (
                name + ". " +
                category_descriptions.get(
                    category, "A grocery product."
                )
            )

            conn.execute("""
                INSERT OR IGNORE INTO products
                (id, name, category, price,
                 description, stock_quantity)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                product_id,
                name,
                category,
                price,
                description,
                99
            ))


# --------------------------------------------------
# CSRF protection
# --------------------------------------------------

def get_csrf_token():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


def valid_csrf_token(token):

    saved_token = session.get("csrf_token")

    return (
        isinstance(token, str)
        and isinstance(saved_token, str)
        and secrets.compare_digest(token, saved_token)
    )


# --------------------------------------------------
# Admin identification and authorization
# --------------------------------------------------

def get_admin_emails():
    """Read administrator emails, one per line.

    Older installations with one email remain supported.
    Blank lines and comments are ignored.
    """
    if not ADMIN_FILE.exists():
        return set()

    return {
        line.strip().lower()
        for line in ADMIN_FILE.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
        and not line.lstrip().startswith("#")
    }


def is_admin():
    customer_id = session.get("customer_id")
    admin_emails = get_admin_emails()

    if not customer_id or not admin_emails:
        return False

    # Verify the logged-in account against the database
    with get_db() as conn:
        customer = conn.execute("""
            SELECT email
            FROM customers
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

    return (
        customer is not None
        and customer["email"].strip().lower() in admin_emails
    )


def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("customer_id"):
            return redirect(url_for("login"))

        if not is_admin():
            abort(403)

        return function(*args, **kwargs)

    return wrapper


# --------------------------------------------------
# Homepage
# --------------------------------------------------

@app.route("/")
def home():

    with get_db() as conn:
        products = conn.execute("""
            SELECT id, name, category, price
            FROM products
            ORDER BY id
        """).fetchall()

    admin_access = is_admin()

    return render_template(
        "index.html",
        products=products,
        customer_name=session.get("customer_name"),
        csrf_token=get_csrf_token(),
        admin_access=admin_access
    )


# --------------------------------------------------
# Product details
# --------------------------------------------------

@app.route("/product/<int:product_id>")
def product_details(product_id):

    with get_db() as conn:
        product = conn.execute("""
            SELECT id, name, category, price,
                   description, stock_quantity
            FROM products
            WHERE id = ?
        """, (product_id,)).fetchone()

    if product is None:
        abort(404)

    return render_template(
        "product_details.html",
        product=product,
        customer_name=session.get("customer_name"),
        csrf_token=get_csrf_token()
    )


# --------------------------------------------------
# Customer order history
# --------------------------------------------------

@app.route("/my-orders")
def my_orders():

    customer_id = session.get("customer_id")

    if not customer_id:
        return redirect(url_for("login"))

    with get_db() as conn:

        customer = conn.execute("""
            SELECT customer_id, full_name
            FROM customers
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        if customer is None:
            session.clear()
            return redirect(url_for("login"))

        saved_orders = conn.execute("""
            SELECT order_id, created_at, total,
                   status, payment_method
            FROM orders
            WHERE customer_id = ?
            ORDER BY created_at DESC, rowid DESC
        """, (customer_id,)).fetchall()

        order_history = []

        for order in saved_orders:

            items = conn.execute("""
                SELECT product_name, quantity, price
                FROM order_items
                WHERE order_id = ?
                ORDER BY id
            """, (order["order_id"],)).fetchall()

            order_history.append({
                "order_id": order["order_id"],
                "date": order["created_at"],
                "total": order["total"],
                "status": order["status"],
                "payment_method": order["payment_method"],
                "items": items
            })

    return render_template(
        "order_history.html",
        orders=order_history,
        customer_name=customer["full_name"],
        csrf_token=get_csrf_token()
    )


# --------------------------------------------------
# Admin order dashboard
# --------------------------------------------------

@app.route("/admin/orders")
@admin_required
def admin_orders():

    with get_db() as conn:

        saved_orders = conn.execute("""
            SELECT order_id, customer_name,
                   delivery_address, payment_method,
                   total, status, created_at
            FROM orders
            ORDER BY created_at DESC, rowid DESC
        """).fetchall()

        all_orders = []

        for order in saved_orders:

            items = conn.execute("""
                SELECT product_name, quantity, price
                FROM order_items
                WHERE order_id = ?
                ORDER BY id
            """, (order["order_id"],)).fetchall()

            all_orders.append({
                "order_id": order["order_id"],
                "customer_name": order["customer_name"],
                "delivery_address": order["delivery_address"],
                "payment_method": order["payment_method"],
                "total": order["total"],
                "status": order["status"],
                "date": order["created_at"],
                "items": items
            })

    return render_template(
        "admin_orders.html",
        orders=all_orders,
        customer_name=session.get("customer_name"),
        csrf_token=get_csrf_token(),
        updated=request.args.get("updated") == "1",
        error=request.args.get("error", "")
    )


# --------------------------------------------------
# Update order statuses
# --------------------------------------------------

@app.route(
    "/admin/orders/<order_id>/status",
    methods=["POST"]
)
@admin_required
def update_order_status(order_id):

    if not valid_csrf_token(
        request.form.get("csrf_token")
    ):
        abort(403)

    new_status = request.form.get("status", "")

    allowed_transitions = {
        "Placed": ["Processing", "Cancelled"],
        "Processing": ["Out for Delivery", "Cancelled"],
        "Out for Delivery": ["Delivered"],
        "Delivered": [],
        "Cancelled": []
    }

    if new_status not in [
        "Processing",
        "Out for Delivery",
        "Delivered",
        "Cancelled"
    ]:
        return redirect(
            url_for("admin_orders", error="invalid")
        )

    with get_db() as conn:

        order = conn.execute("""
            SELECT status
            FROM orders
            WHERE order_id = ?
        """, (order_id,)).fetchone()

        if order is None:
            abort(404)

        current_status = order["status"]

        if new_status not in allowed_transitions.get(
            current_status, []
        ):
            return redirect(
                url_for("admin_orders", error="transition")
            )

        result = conn.execute("""
            UPDATE orders
            SET status = ?
            WHERE order_id = ?
              AND status = ?
        """, (
            new_status,
            order_id,
            current_status
        ))

        if result.rowcount != 1:
            return redirect(
                url_for("admin_orders", error="transition")
            )

    return redirect(
        url_for("admin_orders", updated=1)
    )


# --------------------------------------------------
# Customer registration
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        if not valid_csrf_token(
            request.form.get("csrf_token")
        ):
            abort(403)

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get(
            "confirm_password", ""
        )

        error = None

        if not name or not email or not password:
            error = "Please fill in all fields."

        elif (
            len(name) > 100
            or len(email) > 254
            or "@" not in email
        ):
            error = "Please enter valid account information."

        elif len(password) < 8:
            error = "Password must contain at least 8 characters."

        elif password != confirm_password:
            error = "Passwords do not match."

        if error:
            return render_template(
                "register.html",
                error=error,
                csrf_token=get_csrf_token()
            ), 400

        customer_id = uuid.uuid4().hex
        password_hash = generate_password_hash(password)

        try:
            with get_db() as conn:
                conn.execute("""
                    INSERT INTO customers
                    (customer_id, full_name,
                     email, password_hash)
                    VALUES (?, ?, ?, ?)
                """, (
                    customer_id,
                    name,
                    email,
                    password_hash
                ))

        except sqlite3.IntegrityError:
            return render_template(
                "register.html",
                error="An account with this email already exists.",
                csrf_token=get_csrf_token()
            ), 400

        return redirect(
            url_for("login", registered=1)
        )

    return render_template(
        "register.html",
        error=None,
        csrf_token=get_csrf_token()
    )


# --------------------------------------------------
# Customer login
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        if not valid_csrf_token(
            request.form.get("csrf_token")
        ):
            abort(403)

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        with get_db() as conn:
            customer = conn.execute("""
                SELECT customer_id, full_name, password_hash
                FROM customers
                WHERE email = ?
            """, (email,)).fetchone()

        if customer is None or not check_password_hash(
            customer["password_hash"], password
        ):
            return render_template(
                "login.html",
                error="Incorrect email or password.",
                registered=False,
                csrf_token=get_csrf_token()
            ), 401

        session.clear()

        session["customer_id"] = customer["customer_id"]
        session["customer_name"] = customer["full_name"]
        session["csrf_token"] = secrets.token_hex(32)

        return redirect(url_for("home"))

    registered = request.args.get("registered") == "1"

    return render_template(
        "login.html",
        error=None,
        registered=registered,
        csrf_token=get_csrf_token()
    )


# --------------------------------------------------
# Customer logout
# --------------------------------------------------

@app.route("/logout", methods=["POST"])
def logout():

    if not valid_csrf_token(
        request.form.get("csrf_token")
    ):
        abort(403)

    session.clear()

    return redirect(url_for("home"))


# --------------------------------------------------
# Place a grocery order
# --------------------------------------------------

@app.route("/api/orders", methods=["POST"])
def place_order():

    customer_id = session.get("customer_id")

    if not customer_id:
        return jsonify({
            "error": "Please log in before placing an order."
        }), 401

    if not valid_csrf_token(
        request.headers.get("X-CSRF-Token")
    ):
        return jsonify({
            "error": "Invalid request token. Please refresh the page."
        }), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid order information."
        }), 400

    address = data.get("address", "")
    payment = data.get("payment", "")
    cart = data.get("cart", [])

    if not isinstance(address, str):
        return jsonify({
            "error": "Invalid delivery address."
        }), 400

    address = address.strip()

    if not address or len(address) > 300:
        return jsonify({
            "error": "Please enter a valid delivery address."
        }), 400

    allowed_payments = [
        "cash", "card_demo", "interac_demo"
    ]

    if payment not in allowed_payments:
        return jsonify({
            "error": "Select a valid payment method."
        }), 400

    if not isinstance(cart, list) or len(cart) == 0:
        return jsonify({
            "error": "Your cart is empty."
        }), 400

    if len(cart) > 48:
        return jsonify({
            "error": "Too many cart items."
        }), 400

    with get_db() as conn:
        db_products = conn.execute("""
            SELECT id, name, price, stock_quantity
            FROM products
        """).fetchall()

    product_lookup = {
        product["id"]: product
        for product in db_products
    }

    order_items = []
    seen_ids = set()
    total = Decimal("0.00")

    for item in cart:

        if not isinstance(item, dict):
            return jsonify({
                "error": "Invalid cart item."
            }), 400

        product_id = item.get("id")
        quantity = item.get("quantity")

        if type(product_id) is not int or type(quantity) is not int:
            return jsonify({
                "error": "Invalid product or quantity."
            }), 400

        if product_id not in product_lookup or product_id in seen_ids:
            return jsonify({
                "error": "Invalid or duplicate product."
            }), 400

        if quantity < 1 or quantity > 99:
            return jsonify({
                "error": "Quantity must be between 1 and 99."
            }), 400

        product = product_lookup[product_id]

        if quantity > product["stock_quantity"]:
            return jsonify({
                "error": "Not enough stock for " + product["name"]
            }), 400

        seen_ids.add(product_id)

        price = Decimal(str(product["price"]))
        total += price * quantity

        order_items.append({
            "id": product_id,
            "name": product["name"],
            "quantity": quantity,
            "price": product["price"]
        })

    order_id = uuid.uuid4().hex[:12].upper()

    try:
        with get_db() as conn:

            customer = conn.execute("""
                SELECT full_name
                FROM customers
                WHERE customer_id = ?
            """, (customer_id,)).fetchone()

            if customer is None:
                session.clear()

                return jsonify({
                    "error": "Account not found. Please log in again."
                }), 401

            conn.execute("""
                INSERT INTO orders
                (order_id, customer_id, customer_name,
                 delivery_address, payment_method,
                 total, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                customer_id,
                customer["full_name"],
                address,
                payment,
                float(total),
                "Placed"
            ))

            for item in order_items:
                conn.execute("""
                    INSERT INTO order_items
                    (order_id, product_id, product_name,
                     quantity, price)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    order_id,
                    item["id"],
                    item["name"],
                    item["quantity"],
                    item["price"]
                ))

    except sqlite3.Error:
        return jsonify({
            "error": "Could not save the order."
        }), 500

    return jsonify({
        "message": "Order placed successfully!",
        "order_id": order_id,
        "total": f"{total:.2f}",
        "status": "Placed"
    }), 201


# --------------------------------------------------
# Start FreshCart
# --------------------------------------------------

setup_database()

if __name__ == "__main__":
    app.run(debug=False)
