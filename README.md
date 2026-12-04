
# FreshCart - Online Grocery Delivery System

## CP317A - Software Engineering
Wilfrid Laurier University

**Group:** 17

### Team Members
- Jenil Patel - Product Owner, Frontend and Integration
- Corey Salofsky - Data Management and Backend

## 1. Project Description

FreshCart is an online grocery delivery system developed for our CP317A Software Engineering group project.

The website allows customers to browse grocery products, search for products, view product details, manage their shopping carts, and place orders.

Registered customers can view their previous orders and track their order statuses. Administrators can view customer orders and update delivery statuses.

The main goal of FreshCart is to make grocery shopping simple and convenient through an easy-to-use website.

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
- Increase or decrease quantities
- Remove products from the cart
- View cart totals
- Enter delivery information
- Choose a simulated payment method
- Place orders
- Receive order confirmations
- View previous orders
- Track order delivery status

### Administrator Features

- Administrator login
- Access the Admin Dashboard
- View customer orders
- View order details
- Update order statuses
- Manage the delivery process

### Security Features

- Password hashing
- Login session management
- CSRF protection
- Administrator access restrictions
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

Note:
The instance folder and SQLite database are local files.
They should not be uploaded to the public GitHub repository.

The instance folder and its configuration files are
created automatically or during demo account setup.

## 5. System Requirements

Before installing FreshCart, make sure the computer has:

- Python 3.12
- pip
- A modern web browser
- Internet access to download Python dependencies

Visual Studio Code is recommended but not required.

## 6. Installation Instructions

### Step 1: Download the Project

Download the project from GitHub:

https://github.com/Jenil171/CP317-Group17-FreshCart

Alternatively, clone the repository:

    git clone https://github.com/Jenil171/CP317-Group17-FreshCart.git

Open the downloaded project folder.

### Step 2: Create a Virtual Environment

Open a terminal in the project folder.

For macOS or Linux:

    python3 -m venv .venv

For Windows:

    py -m venv .venv

### Step 3: Activate the Virtual Environment

For macOS or Linux:

    source .venv/bin/activate

For Windows Command Prompt:

    .venv\Scripts\activate

For Windows PowerShell:

    .venv\Scripts\Activate.ps1

### Step 4: Install Required Packages

Run:

    python -m pip install -r requirements.txt

This installs Flask 3.1.3 and its required dependencies.

### Step 5: Set Up Demo Accounts

Run:

    python setup_demo_accounts.py

The script initializes the database and prepares the
demo customer and administrator accounts.

The terminal will ask you to enter two different
test-only passwords.

Password characters will not appear while typing.

Both passwords must contain at least 8 characters.

### Step 6: Start the Application

Run:

    python app.py

The Flask development server will start.

### Step 7: Open FreshCart

Open a web browser and visit:

http://127.0.0.1:5000/

The FreshCart homepage should appear.

To stop the application, press Ctrl+C in the terminal.

## 7. Database Setup

FreshCart uses SQLite to store application data.

The application automatically creates the required
database tables when it starts.

The database contains the following tables:

- customers
- products
- orders
- order_items

The application also loads a sample grocery product
catalogue when the products table is empty.

No separate database server is required.

The local database file is named:

freshcart.db

It is stored in the main project folder.

The database is excluded from GitHub to avoid
uploading customer information.

## 8. Evaluator Test Accounts

FreshCart includes a setup script named:

setup_demo_accounts.py

The script creates or updates two demo accounts.

### Demo Customer Account

Name: Demo Customer

Email: freshcart.customer@example.com

Password: Chosen during setup

The customer account can be used to:

1. Browse grocery products.
2. Search and filter products.
3. View product details.
4. Add products to the cart.
5. Update cart quantities.
6. Complete checkout.
7. View order history.
8. Track order delivery status.

### Demo Administrator Account

Name: Demo Administrator

Email: freshcart.admin@example.com

Password: Chosen during setup

The administrator account can be used to:

1. Log in to FreshCart.
2. Open Admin Dashboard.
3. View customer orders.
4. Review order details.
5. Update order statuses.

### How the Setup Script Works

Run:

    python setup_demo_accounts.py

The script asks for a customer password and a
different administrator password.

It creates the demo accounts if they do not exist.

If the accounts already exist, the script updates
their passwords.

It also configures the administrator email in:

instance/admin_email.txt

The passwords are securely hashed before being
stored in the SQLite database.

Important:
Running this setup script again changes the passwords
of the two demo accounts.

Use this script only in a development or evaluation
environment.

Do not use personal passwords.

## 9. How to Use FreshCart

### Customer Shopping Process

1. Start the FreshCart application.
2. Open the website in a browser.
3. Log in with the demo customer account.
4. Browse the available grocery products.
5. Search or filter products if needed.
6. Select a product to view more information.
7. Add products to the shopping cart.
8. Adjust product quantities.
9. Review the cart total.
10. Proceed to checkout.
11. Enter a test delivery address.
12. Select a simulated payment method.
13. Confirm the order.
14. View the order confirmation.
15. Open My Orders.
16. Review the order and its delivery status.

### Administrator Order Management

1. Log out of the customer account.
2. Log in with the demo administrator account.
3. Open Admin Dashboard.
4. Review the list of customer orders.
5. Find an order that needs updating.
6. Select the appropriate delivery status.
7. Save the updated status.
8. Confirm the change appears on the dashboard.

The customer can log in again to view the updated
order status under My Orders.

## 10. Order Status Tracking

FreshCart uses four order delivery stages:

1. Placed
2. Processing
3. Out for Delivery
4. Delivered

The administrator updates order statuses manually.

Customers can view the latest saved status through
the My Orders page.

## 11. Payment Methods

FreshCart supports simulated checkout methods:

- Cash on Delivery
- Demo Card Payment
- Demo Interac Payment

The card and Interac options are demonstration
features and do not process real payments.

No real banking or card information is required.

## 12. Testing

FreshCart was tested during Sprint 3 through
manual functional and integration testing.

The main tests included:

- Customer registration
- Customer login and logout
- Product details
- Product search and filtering
- Shopping cart calculations
- Checkout and order confirmation
- Customer order history
- Administrator order management
- Order status updates
- Customer order tracking
- Unauthorized administrator access
- CSRF protection
- Invalid product URL handling

All 12 planned Sprint 3 integration tests passed.

The demo customer and administrator accounts were
also tested locally after setup.

The application should be tested again after a fresh
installation on another computer.

## 13. Known Limitations

FreshCart is an educational prototype.

Current limitations include:

- No live payment gateway.
- Card and Interac payments are simulated.
- Delivery statuses are updated manually.
- No real-time delivery tracking.
- Product information uses a sample catalogue.
- Inventory is not automatically reduced after checkout.
- The website runs locally using Flask.
- Production deployment has not been completed.

## 14. Security and Privacy

FreshCart includes basic security measures such as:

- Password hashing using Werkzeug
- CSRF protection
- Login session management
- Administrator-only access controls
- Customer-specific order access
- Private Flask secret key storage

The following files and folders must remain private:

- instance/
- freshcart.db
- .venv/
- .env

These local files should not be uploaded to
the public GitHub repository.

FreshCart is designed for academic demonstration.
It has not undergone a complete production
security audit.

## 15. GitHub Repository

Project source code:

https://github.com/Jenil171/CP317-Group17-FreshCart

The repository is intended to contain the source
code, installation instructions, and demo account
setup script.

Private local database files, passwords, and
configuration keys are not required in the repository.

## 16. Final Project Information

Course: CP317A - Software Engineering

Project: FreshCart - Online Grocery Delivery System

Group: 17

University: Wilfrid Laurier University

### Project Summary

FreshCart combines frontend development, backend
processing, SQLite database management, testing,
and basic security features into a working online
grocery ordering system.

The final system allows customers to complete a
shopping workflow from product browsing to order
tracking.

It also provides administrators with tools to
manage customer orders and delivery statuses.
