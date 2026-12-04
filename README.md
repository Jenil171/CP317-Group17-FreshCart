
# FreshCart - Online Grocery Delivery System

## CP317A - Software Engineering
Wilfrid Laurier University

**Group:** 17

### Team Members
- Jenil Patel - Product Owner, Frontend and Integration
- Corey Salofsky - Data Management and Backend

## 1. Project Description

FreshCart is an online grocery delivery system developed for
our CP317A Software Engineering group project.

The website allows customers to browse grocery products,
search and filter products, view product details, manage
their shopping carts, and place orders.

Registered customers can view their previous orders and
track their order statuses. Administrators can view
customer orders and update delivery statuses.

The main goal of FreshCart is to provide a simple and
convenient online grocery shopping experience.

## 2. Technologies Used

- Python 3.12
- Flask 3.1.3
- SQLite
- HTML
- CSS
- JavaScript
- Visual Studio Code
- Git and GitHub

## 3. Main Features

### Customer Features

- Customer registration
- Customer login and logout
- Browse grocery products
- Search for products
- Filter products by category
- View product details
- Add products to the shopping cart
- Increase or decrease product quantities
- Remove products from the cart
- View shopping cart totals
- Enter delivery information
- Select a simulated payment method
- Place orders
- Receive order confirmations
- View previous orders
- Track order delivery status

### Administrator Features

- Administrator login
- Access the Admin Dashboard
- View customer orders
- Review order details
- Update delivery statuses
- Cancel eligible orders

### Security Features

- Password hashing
- Login session management
- CSRF protection
- Administrator access restrictions
- Support for multiple administrator accounts
- Customer-specific order access
- Private configuration files

## 4. Project Structure

CP-317/
    app.py
    setup_demo_accounts.py
    requirements.txt
    README.md
    .gitignore

    templates/
        index.html
        login.html
        register.html
        product_details.html
        order_history.html
        admin_orders.html

    static/
        style.css
        script.js

    instance/
        admin_email.txt
        secret_key.txt

    freshcart.db

The instance folder and freshcart.db are local files.
They are not included in the GitHub repository.

The application creates its required local database
and configuration files during startup and setup.

## 5. System Requirements

To run FreshCart, the computer requires:

- Python 3.12
- pip
- A modern web browser
- Internet access to install dependencies

Visual Studio Code is recommended but not required.

## 6. Installation Instructions

### Step 1: Download the Project

GitHub repository:

https://github.com/Jenil171/CP317-Group17-FreshCart

Clone the repository using:

    git clone https://github.com/Jenil171/CP317-Group17-FreshCart.git

Open the downloaded project folder.

Note:
The repository is private. The evaluator must have
repository access or receive the clean source-code ZIP.

### Step 2: Create a Virtual Environment

Open a terminal in the project folder.

For macOS/Linux:

    python3 -m venv .venv

For Windows:

    py -m venv .venv

### Step 3: Activate the Virtual Environment

For macOS/Linux:

    source .venv/bin/activate

For Windows Command Prompt:

    .venv\Scripts\activate

For Windows PowerShell:

    .venv\Scripts\Activate.ps1

### Step 4: Install Dependencies

Run:

    python -m pip install -r requirements.txt

This installs Flask 3.1.3 and its dependencies.

### Step 5: Set Up Demo Accounts

Run:

    python setup_demo_accounts.py

The script initializes the local database and
creates two demo accounts.

It also allows an existing registered administrator
to be added to the administrator list.

Enter one password for the customer account and
a different password for the administrator account.

Each password must contain at least 8 characters.

Password characters will not appear while typing.

### Step 6: Start the Website

Run:

    python app.py

The Flask development server starts locally.

### Step 7: Open FreshCart

Open a browser and visit:

http://127.0.0.1:5000/

The FreshCart homepage should appear.

Press Ctrl+C in the terminal to stop the server.

## 7. Database Setup

FreshCart uses SQLite to store application data.

The database contains four main tables:

- customers
- products
- orders
- order_items

The application automatically creates the required
tables if they do not exist.

It also inserts a sample catalogue of 48 grocery
products when the product table is empty.

No separate database server is required.

The local SQLite database file is:

freshcart.db

This file is excluded from GitHub to protect
locally stored customer and order information.

## 8. Evaluator Test Accounts

FreshCart provides two demo accounts through
setup_demo_accounts.py.

### Demo Customer

Name: Demo Customer

Email: freshcart.customer@example.com

Password: Chosen when the setup script runs

The customer account can be used to:

1. Browse grocery products.
2. Search and filter products.
3. View product details.
4. Add items to the shopping cart.
5. Update quantities.
6. Complete checkout.
7. View order history.
8. Track delivery status.

### Demo Administrator

Name: Demo Administrator

Email: freshcart.admin@example.com

Password: Chosen when the setup script runs

The administrator account can be used to:

1. Log in to FreshCart.
2. Open Admin Dashboard.
3. View customer orders.
4. Review order details.
5. Update order statuses.
6. Cancel eligible orders.

### Demo Account Setup Procedure

Run:

    python setup_demo_accounts.py

The script creates the demo accounts if they
do not already exist.

If they already exist, the script updates their
password hashes.

It adds the demo administrator email to:

instance/admin_email.txt

Existing administrator emails are preserved.

You can add an existing registered administrator
when the script asks for an optional additional email.

The file supports multiple administrators, with
one email address on each line.

Changing administrator permissions does not change
the account's login password.

Passwords are hashed using Werkzeug before storage.

Important:

- Use test-only passwords.
- Do not use personal passwords.
- Do not upload private credentials to GitHub.
- Running the script again updates the demo passwords.
- Other administrator passwords remain unchanged.
- The script is intended for local evaluation.

The evaluator should choose their own demo passwords
when running the setup script.

## 9. Multiple Administrator Accounts

FreshCart supports more than one administrator.

Administrator email addresses are stored in:

instance/admin_email.txt

Each administrator email must be written on a
separate line.

Example:

    admin1@example.com
    admin2@example.com

Every administrator must have a registered FreshCart
account and use their own login password.

After signing in, an authorized administrator can
access the Admin Dashboard and manage orders.

Administrator access does not bypass the normal
login and password verification process.

The instance folder must remain private and must
not be uploaded to GitHub.

## 10. How to Use FreshCart

### Customer Shopping Process

1. Open FreshCart in a browser.
2. Log in with the demo customer account.
3. Browse the grocery catalogue.
4. Search or filter products.
5. Select a product to view its details.
6. Add products to the shopping cart.
7. Adjust product quantities.
8. Review the cart total.
9. Proceed to checkout.
10. Enter a test delivery address.
11. Select a simulated payment method.
12. Confirm the order.
13. View the order confirmation.
14. Open My Orders.
15. Review the order and its delivery status.

### Administrator Order Management

1. Log out of the customer account.
2. Log in with an authorized administrator account.
3. Open Admin Dashboard.
4. Review customer orders.
5. Select an order for status management.
6. Choose an allowed status.
7. Save the update.
8. Confirm the new status appears.

The customer can log in again and see the updated
order status under My Orders.

## 11. Order Status Tracking

FreshCart uses four main delivery stages:

1. Placed
2. Processing
3. Out for Delivery
4. Delivered

The system also supports:

- Cancelled

### Allowed Status Changes

Placed -> Processing

Placed -> Cancelled

Processing -> Out for Delivery

Processing -> Cancelled

Out for Delivery -> Delivered

Delivered and Cancelled are final statuses.

Administrators update order statuses manually.

Customers can view the latest saved status
on their My Orders page.

## 12. Payment Methods

FreshCart supports simulated checkout methods:

- Cash on Delivery
- Demo Card Payment
- Demo Interac Payment

Demo Card and Demo Interac do not process
real transactions.

No real banking or payment card details are required.

FreshCart is an educational demonstration system.

## 13. Testing

FreshCart was tested during Sprint 3 using
manual functional and integration testing.

The tested functions included:

- Customer registration
- Customer login and logout
- Product browsing and details
- Search and category filtering
- Shopping cart management
- Cart total calculations
- Checkout and order confirmation
- Customer order history
- Administrator order management
- Order status updates
- Customer order tracking
- Unauthorized administrator access
- CSRF protection
- Invalid product URL handling

All 12 planned Sprint 3 integration tests passed.

The demo customer and administrator accounts
were tested locally after setup.

The multiple-administrator update should also
be tested before final submission.

A fresh-install test is recommended.

## 14. Known Limitations

FreshCart is an educational prototype.

Current limitations include:

- No real payment gateway integration.
- Card and Interac payments are simulated.
- Delivery status updates are manual.
- No GPS-based delivery tracking.
- Product data uses a sample catalogue.
- Inventory is not automatically reduced after checkout.
- The application runs locally using Flask.
- Production deployment has not been completed.

## 15. Security and Privacy

FreshCart includes:

- Password hashing using Werkzeug
- CSRF protection
- Login session management
- Administrator authorization
- Customer-specific order access
- Private Flask secret key storage
- Basic HTTP security headers

The following files and folders must remain private:

- instance/
- freshcart.db
- .venv/
- .env

These are excluded from GitHub using .gitignore.

FreshCart has not undergone a full production
security audit and is intended for academic use.

## 16. GitHub Repository

FreshCart source code:

https://github.com/Jenil171/CP317-Group17-FreshCart

The repository contains:

- Flask application source
- HTML templates
- CSS and JavaScript files
- Python dependency requirements
- Demo account setup script
- Project README

The repository is private.

The evaluator must have repository access
or receive the clean source-code ZIP.

Private local database and configuration files
are not included in the submitted source code.

## 17. Final Project Information

Course: CP317A - Software Engineering

Project: FreshCart - Online Grocery Delivery System

Group: 17

University: Wilfrid Laurier University

### Project Summary

FreshCart combines frontend development,
backend processing, database management,
testing, and basic security features into
a functional grocery ordering system.

Customers can browse products, manage carts,
place orders, and track order statuses.

Administrators can review orders, update
delivery statuses, and cancel eligible orders.

FreshCart demonstrates the software engineering
process through planning, implementation,
testing, and final system delivery.
