
// FreshCart - Online Grocery Delivery System
// CP317 Group 17

// Product search elements
const searchInput = document.getElementById("searchInput");
const categoryFilter = document.getElementById("categoryFilter");
const clearButton = document.getElementById("clearFilters");
const productCards = document.querySelectorAll(".product-card");
const productCount = document.getElementById("productCount");
const noResults = document.getElementById("noResults");

// Shopping cart elements
const cartItems = document.getElementById("cartItems");
const cartSubtotal = document.getElementById("cartSubtotal");
const cartCount = document.getElementById("cartCount");
const emptyCart = document.getElementById("emptyCart");
const clearCartButton = document.getElementById("clearCart");

// Checkout elements
const checkoutForm = document.getElementById("checkoutForm");
const checkoutTotal = document.getElementById("checkoutTotal");
const placeOrderButton = document.getElementById("placeOrderButton");
const checkoutMessage = document.getElementById("checkoutMessage");
const orderConfirmation = document.getElementById("orderConfirmation");
const csrfToken = document.getElementById("csrfToken").value;

// Read product information
const products = [];

productCards.forEach(function(card) {
    products.push({
        id: Number(card.dataset.id),
        name: card.dataset.name,
        price: Number(card.dataset.price)
    });
});

// Load saved cart from the browser
let cart = {};

try {
    const savedCart = JSON.parse(
        localStorage.getItem("freshcartCart") || "{}"
    );

    if (savedCart && typeof savedCart === "object" &&
        !Array.isArray(savedCart)) {
        cart = savedCart;
    }
} catch (error) {
    cart = {};
}

// Remove invalid saved items
const cleanedCart = {};

products.forEach(function(product) {
    const quantity = cart[product.id];

    if (Number.isInteger(quantity) &&
        quantity > 0 && quantity <= 99) {
        cleanedCart[product.id] = quantity;
    }
});

cart = cleanedCart;


// Search and filter products
function filterProducts() {
    const searchText = searchInput.value.toLowerCase().trim();
    const selectedCategory = categoryFilter.value;

    let visibleCount = 0;

    productCards.forEach(function(card) {
        const name = card.dataset.name.toLowerCase();
        const category = card.dataset.category;

        const matchesSearch = name.includes(searchText);
        const matchesCategory =
            selectedCategory === "all" ||
            category === selectedCategory;

        if (matchesSearch && matchesCategory) {
            card.hidden = false;
            visibleCount++;
        } else {
            card.hidden = true;
        }
    });

    productCount.textContent =
        "Showing " + visibleCount + " of " +
        productCards.length + " products";

    noResults.hidden = visibleCount !== 0;
}


// Reset search filters
function clearFilters() {
    searchInput.value = "";
    categoryFilter.value = "all";

    filterProducts();
}


// Save the shopping cart
function saveCart() {
    localStorage.setItem("freshcartCart", JSON.stringify(cart));
}


// Add a product to the cart
function addToCart(productId) {
    const quantity = cart[productId] || 0;

    if (quantity >= 99) {
        alert("Maximum quantity is 99 per product.");
        return;
    }

    cart[productId] = quantity + 1;

    saveCart();
    displayCart();
}


// Increase or decrease quantity
function updateQuantity(productId, change) {
    if (!cart[productId]) {
        return;
    }

    const newQuantity = cart[productId] + change;

    if (newQuantity <= 0) {
        delete cart[productId];
    } else if (newQuantity <= 99) {
        cart[productId] = newQuantity;
    }

    saveCart();
    displayCart();
}


// Remove a product completely
function removeFromCart(productId) {
    delete cart[productId];

    saveCart();
    displayCart();
}


// Display the shopping cart
function displayCart() {
    cartItems.innerHTML = "";

    let totalCents = 0;
    let totalQuantity = 0;

    products.forEach(function(product) {
        const quantity = cart[product.id] || 0;

        if (quantity > 0) {
            const priceCents = Math.round(product.price * 100);
            const itemCents = priceCents * quantity;

            totalCents += itemCents;
            totalQuantity += quantity;

            const row = document.createElement("div");
            row.className = "cart-item";

            const info = document.createElement("div");
            info.className = "cart-item-info";

            const name = document.createElement("strong");
            name.textContent = product.name;

            const price = document.createElement("p");
            price.textContent =
                "$" + product.price.toFixed(2) + " each";

            info.appendChild(name);
            info.appendChild(price);

            // Quantity buttons
            const controls = document.createElement("div");
            controls.className = "quantity-controls";

            const minusButton = document.createElement("button");
            minusButton.type = "button";
            minusButton.textContent = "-";
            minusButton.setAttribute(
                "aria-label", "Decrease " + product.name
            );

            minusButton.addEventListener("click", function() {
                updateQuantity(product.id, -1);
            });

            const quantityText = document.createElement("span");
            quantityText.textContent = quantity;

            const plusButton = document.createElement("button");
            plusButton.type = "button";
            plusButton.textContent = "+";
            plusButton.setAttribute(
                "aria-label", "Increase " + product.name
            );

            plusButton.addEventListener("click", function() {
                updateQuantity(product.id, 1);
            });

            controls.appendChild(minusButton);
            controls.appendChild(quantityText);
            controls.appendChild(plusButton);

            const total = document.createElement("strong");
            total.textContent =
                "$" + (itemCents / 100).toFixed(2);

            const removeButton = document.createElement("button");
            removeButton.type = "button";
            removeButton.className = "remove-btn";
            removeButton.textContent = "Remove";

            removeButton.addEventListener("click", function() {
                removeFromCart(product.id);
            });

            row.appendChild(info);
            row.appendChild(controls);
            row.appendChild(total);
            row.appendChild(removeButton);

            cartItems.appendChild(row);
        }
    });

    const subtotal = (totalCents / 100).toFixed(2);

    cartSubtotal.textContent = subtotal;
    cartCount.textContent = totalQuantity;

    // Some elements only exist when logged in
    if (checkoutTotal) {
        checkoutTotal.textContent = subtotal;
    }

    if (placeOrderButton) {
        placeOrderButton.disabled = totalQuantity === 0;
    }

    emptyCart.hidden = totalQuantity > 0;
    clearCartButton.disabled = totalQuantity === 0;
}


// Add to Cart button events
productCards.forEach(function(card) {
    const button = card.querySelector(".cart-btn");
    const productId = Number(card.dataset.id);

    button.addEventListener("click", function() {
        addToCart(productId);
    });
});


// Clear shopping cart
clearCartButton.addEventListener("click", function() {
    cart = {};
    saveCart();
    displayCart();
});


// Checkout is only available when logged in
if (checkoutForm) {

    checkoutForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const address = document.getElementById(
            "deliveryAddress"
        ).value.trim();

        const payment = document.getElementById(
            "paymentMethod"
        ).value;

        checkoutMessage.textContent = "";
        orderConfirmation.hidden = true;

        const orderCart = [];

        products.forEach(function(product) {
            const quantity = cart[product.id] || 0;

            if (quantity > 0) {
                orderCart.push({
                    id: product.id,
                    quantity: quantity
                });
            }
        });

        if (!address || !payment) {
            checkoutMessage.textContent =
                "Please complete all checkout fields.";
            return;
        }

        if (orderCart.length === 0) {
            checkoutMessage.textContent =
                "Your shopping cart is empty.";
            return;
        }

        placeOrderButton.disabled = true;
        placeOrderButton.textContent = "Placing Order...";

        try {
            const response = await fetch("/api/orders", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-Token": csrfToken
                },
                body: JSON.stringify({
                    address: address,
                    payment: payment,
                    cart: orderCart
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to place order."
                );
            }

            // Show the successful order confirmation
            document.getElementById(
                "confirmedOrderId"
            ).textContent = result.order_id;

            document.getElementById(
                "confirmedTotal"
            ).textContent = result.total;

            orderConfirmation.hidden = false;

            // Empty the cart only after success
            cart = {};
            saveCart();
            displayCart();
            checkoutForm.reset();

            orderConfirmation.scrollIntoView({
                behavior: "smooth",
                block: "center"
            });

        } catch (error) {
            checkoutMessage.textContent = error.message;

        } finally {
            placeOrderButton.textContent = "Place Order";
            placeOrderButton.disabled =
                Object.keys(cart).length === 0;
        }
    });
}


// Search and category events
searchInput.addEventListener("input", filterProducts);
categoryFilter.addEventListener("change", filterProducts);
clearButton.addEventListener("click", clearFilters);

// Start the page
filterProducts();
saveCart();
displayCart();

console.log("FreshCart website loaded successfully.");
