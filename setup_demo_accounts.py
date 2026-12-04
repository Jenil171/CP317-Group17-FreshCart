
import sqlite3
import uuid
from pathlib import Path
from getpass import getpass

from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "freshcart.db"
INSTANCE_DIR = BASE_DIR / "instance"


def create_account(name, email, password):
    with sqlite3.connect(DATABASE) as conn:
        existing = conn.execute(
            "SELECT customer_id FROM customers WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            conn.execute(
                "UPDATE customers SET password_hash = ? WHERE email = ?",
                (generate_password_hash(password), email)
            )
            print(f"Password updated: {email}")
            return

        conn.execute(
            """
            INSERT INTO customers
            (customer_id, full_name, email, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                uuid.uuid4().hex,
                name,
                email,
                generate_password_hash(password)
            )
        )

        print(f"Account created: {email}")


def main():
    # Initialize database tables using the existing application
    from app import setup_database
    setup_database()

    customer_email = "freshcart.customer@example.com"
    admin_email = "freshcart.admin@example.com"

    print("\nFreshCart Demo Account Setup")
    print("----------------------------")

    print("You will now create passwords for the demo accounts.")
    print("Passwords will not appear while typing.\n")

    customer_password = getpass(
        "Enter NEW demo customer password: "
    )

    admin_password = getpass(
        "Enter NEW demo admin password: "
    )

    if len(customer_password) < 8 or len(admin_password) < 8:
        print("\nError: Both passwords must contain at least 8 characters.")
        return

    if customer_password == admin_password:
        print("\nError: Use different passwords for the two accounts.")
        return

    create_account(
        "Demo Customer",
        customer_email,
        customer_password
    )

    create_account(
        "Demo Administrator",
        admin_email,
        admin_password
    )

    INSTANCE_DIR.mkdir(exist_ok=True)

    (INSTANCE_DIR / "admin_email.txt").write_text(
        admin_email,
        encoding="utf-8"
    )

    print("\nDemo account setup complete!")
    print("--------------------------------")
    print("Customer email:", customer_email)
    print("Administrator email:", admin_email)
    print("Passwords have been securely hashed in the database.")
    print("Remember the passwords you entered.")
    print("--------------------------------")


if __name__ == "__main__":
    main()
