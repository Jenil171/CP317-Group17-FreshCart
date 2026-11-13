
from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, session
)
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path
from decimal import Decimal
import sqlite3
import uuid
import secrets

app = Flask(__name__)

# Project folders
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "freshcart.db"
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)

# Keep the session key the same after Flask restarts.
# This file must not be uploaded to GitHub.
SECRET_FILE = INSTANCE_DIR / "secret_key.txt"

if not SECRET_FILE.exists():
    SECRET_FILE.write_text(secrets.token_hex(32))

app.secret_key = SECRET_FILE.read_text().strip()

# Basic session settings for local development
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Sample groceries - prices in Canadian dollars
products = [
    # Fruits
    {"id": 1, "name": "Red Apples", "category": "Fruits", "price": 3.99},
    {"id": 2, "name": "Bananas", "category": "Fruits", "price": 1.99},
    {"id": 3, "name": "Oranges", "category": "Fruits", "price": 4.49},
    {"id": 4, "name": "Strawberries", "category": "Fruits", "price": 5.99},
    {"id": 5, "name": "Grapes", "category": "Fruits", "price": 4.99},
    {"id": 6, "name": "Mangoes", "category": "Fruits", "price": 2.49},

    # Vegetables
    {"id": 7, "name": "Carrots", "category": "Vegetables", "price": 2.49},
    {"id": 8, "name": "Broccoli", "category": "Vegetables", "price": 2.99},
    {"id": 9, "name": "Potatoes", "category": "Vegetables", "price": 3.99},
    {"id": 10, "name": "Tomatoes", "category": "Vegetables", "price": 3.49},
    {"id": 11, "name": "Onions", "category": "Vegetables", "price": 2.99},
    {"id": 12, "name": "Spinach", "category": "Vegetables", "price": 3.49},

    # Dairy and Eggs
    {"id": 13, "name": "Whole Milk", "category": "Dairy & Eggs", "price": 4.25},
    {"id": 14, "name": "Cheddar Cheese", "category": "Dairy & Eggs", "price": 5.99},
    {"id": 15, "name": "Greek Yogurt", "category": "Dairy & Eggs", "price": 4.49},
    {"id": 16, "name": "Butter", "category": "Dairy & Eggs", "price": 5.49},
    {"id": 17, "name": "Large Eggs", "category": "Dairy & Eggs", "price": 4.29},
    {"id": 18, "name": "Whipping Cream", "category": "Dairy & Eggs", "price": 3.99},

    # Bakery
    {"id": 19, "name": "Whole Wheat Bread", "category": "Bakery", "price": 3.49},
    {"id": 20, "name": "Croissants", "category": "Bakery", "price": 4.99},
    {"id": 21, "name": "Bagels", "category": "Bakery", "price": 3.99},
    {"id": 22, "name": "Blueberry Muffins", "category": "Bakery", "price": 5.49},
    {"id": 23, "name": "French Baguette", "category": "Bakery", "price": 2.99},
    {"id": 24, "name": "Chocolate Cookies", "category": "Bakery", "price": 4.49},

    # Snacks
    {"id": 25, "name": "Potato Chips", "category": "Snacks", "price": 2.99},
    {"id": 26, "name": "Popcorn", "category": "Snacks", "price": 3.49},
    {"id": 27, "name": "Milk Chocolate", "category": "Snacks", "price": 2.49},
    {"id": 28, "name": "Granola Bars", "category": "Snacks", "price": 4.99},
    {"id": 29, "name": "Salted Crackers", "category": "Snacks", "price": 3.29},
    {"id": 30, "name": "Pretzels", "category": "Snacks", "price": 2.99},

    # Beverages
    {"id": 31, "name": "Orange Juice", "category": "Beverages", "price": 4.99},
    {"id": 32, "name": "Apple Juice", "category": "Beverages", "price": 3.99},
    {"id": 33, "name": "Bottled Water", "category": "Beverages", "price": 2.99},
    {"id": 34, "name": "Cola", "category": "Beverages", "price": 2.49},
    {"id": 35, "name": "Iced Tea", "category": "Beverages", "price": 3.49},
    {"id": 36, "name": "Ground Coffee", "category": "Beverages", "price": 8.99},

    # Frozen Foods
    {"id": 37, "name": "Frozen Pizza", "category": "Frozen Foods", "price": 7.99},
    {"id": 38, "name": "French Fries", "category": "Frozen Foods", "price": 4.49},
    {"id": 39, "name": "Vanilla Ice Cream", "category": "Frozen Foods", "price": 5.99},
    {"id": 40, "name": "Mixed Vegetables", "category": "Frozen Foods", "price": 3.99},
    {"id": 41, "name": "Frozen Berries", "category": "Frozen Foods", "price": 6.99},
    {"id": 42, "name": "Frozen Dumplings", "category": "Frozen Foods", "price": 7.49},

    # Household Essentials
    {"id": 43, "name": "Dish Soap", "category": "Household Essentials", "price": 3.99},
    {"id": 44, "name": "Laundry Detergent", "category": "Household Essentials", "price": 11.99},
    {"id": 45, "name": "Paper Towels", "category": "Household Essentials", "price": 6.99},
    {"id": 46, "name": "Facial Tissues", "category": "Household Essentials", "price": 3.49},
    {"id": 47, "name": "Trash Bags", "category": "Household Essentials", "price": 7.99},
    {"id": 48, "name": "Hand Soap", "category": "Household Essentials", "price": 3.29}
]


# Connect to SQLite
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create tables and update the existing orders table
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

        # Add customer_id if the orders table already exists
        columns = conn.execute(
            "PRAGMA table_info(orders)"
        ).fetchall()

        column_names = [column["name"] for column in columns]

        if "customer_id" not in column_names:
            conn.execute("""
                ALTER TABLE orders
                ADD COLUMN customer_id TEXT
                REFERENCES customers(customer_id)
            """)


# Generate a token for authenticated form requests
def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


# Check the token sent with a request
def valid_csrf_token(token):
    saved_token = session.get("csrf_token")

    return (
        isinstance(token, str)
        and isinstance(saved_token, str)
        and secrets.compare_digest(token, saved_token)
    )


# Homepage
@app.route("/")
def home():
    customer_name = session.get("customer_name")

    return render_template(
        "index.html",
        products=products,
        customer_name=customer_name,
        csrf_token=get_csrf_token()
    )


# Customer registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            return render_template(
                "register.html",
                error="Please fill in all fields."
            )

        if len(name) > 100 or len(email) > 254 or "@" not in email:
            return render_template(
                "register.html",
                error="Please enter valid account information."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must contain at least 8 characters."
            )

        if password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match."
            )

        customer_id = uuid.uuid4().hex
        password_hash = generate_password_hash(password)

        try:
            with get_db() as conn:
                conn.execute("""
                    INSERT INTO customers
                    (customer_id, full_name, email, password_hash)
                    VALUES (?, ?, ?, ?)
                """, (customer_id, name, email, password_hash))

        except sqlite3.IntegrityError:
            return render_template(
                "register.html",
                error="An account with this email already exists."
            )

        return redirect(url_for("login", registered=1))

    return render_template("register.html", error=None)


# Customer login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with get_db() as conn:
            customer = conn.execute("""
                SELECT * FROM customers
                WHERE email = ?
            """, (email,)).fetchone()

        if customer is None or not check_password_hash(
            customer["password_hash"], password
        ):
            return render_template(
                "login.html",
                error="Incorrect email or password.",
                registered=False
            )

        # Store customer information in the session
        session.clear()
        session["customer_id"] = customer["customer_id"]
        session["customer_name"] = customer["full_name"]
        session["csrf_token"] = secrets.token_hex(32)

        return redirect(url_for("home"))

    registered = request.args.get("registered") == "1"

    return render_template(
        "login.html",
        error=None,
        registered=registered
    )


# Customer logout
@app.route("/logout", methods=["POST"])
def logout():

    if not valid_csrf_token(request.form.get("csrf_token")):
        return "Invalid request token.", 403

    session.clear()
    return redirect(url_for("home"))


# Place a grocery order
@app.route("/api/orders", methods=["POST"])
def place_order():

    # Customer must be logged in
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

    allowed_payments = ["cash", "card_demo", "interac_demo"]

    if payment not in allowed_payments:
        return jsonify({
            "error": "Select a valid payment method."
        }), 400

    if not isinstance(cart, list) or len(cart) == 0:
        return jsonify({
            "error": "Your cart is empty."
        }), 400

    if len(cart) > len(products):
        return jsonify({
            "error": "Too many cart items."
        }), 400

    # Check all products using the server's catalogue
    product_lookup = {p["id"]: p for p in products}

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

        seen_ids.add(product_id)

        product = product_lookup[product_id]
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

            # Use the logged-in customer's saved name
            customer = conn.execute("""
                SELECT full_name FROM customers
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
                 delivery_address, payment_method, total, status)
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
                    (order_id, product_id, product_name, quantity, price)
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


# Initialize the database before running Flask
setup_database()

if __name__ == "__main__":
    app.run(debug=True)
