let token = localStorage.getItem("shopkart_token") || "";
let selectedCategory = "All";

function setMessage(text, type = "success") {
  const el = document.getElementById("message");
  el.className = type;
  el.innerText = text;
  if (text) {
    setTimeout(() => { el.innerText = ""; }, 3000);
  }
}

function authHeaders() {
  return {
    "Content-Type": "application/json",
    "Authorization": "Bearer " + token
  };
}

function updateAuthUi() {
  document.getElementById("loginButton").classList.toggle("hidden", !!token);
  document.getElementById("logoutButton").classList.toggle("hidden", !token);
}

function openAuth() {
  document.getElementById("authModal").classList.remove("hidden");
}

function closeAuth() {
  document.getElementById("authModal").classList.add("hidden");
}

async function register() {
  const payload = {
    name: document.getElementById("name").value,
    email: document.getElementById("email").value,
    password: document.getElementById("password").value
  };

  const res = await fetch("/api/register", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });

  const data = await res.json();
  if (!res.ok) {
    setMessage(data.detail || "Register failed", "error");
    return;
  }

  token = data.token;
  localStorage.setItem("shopkart_token", token);
  closeAuth();
  updateAuthUi();
  loadCartCount();
  setMessage("Registered successfully");
}

async function login() {
  const payload = {
    email: document.getElementById("email").value,
    password: document.getElementById("password").value
  };

  const res = await fetch("/api/login", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });

  const data = await res.json();
  if (!res.ok) {
    setMessage(data.detail || "Login failed", "error");
    return;
  }

  token = data.token;
  localStorage.setItem("shopkart_token", token);
  closeAuth();
  updateAuthUi();
  loadCartCount();
  setMessage("Login successful");
}

function logout() {
  token = "";
  localStorage.removeItem("shopkart_token");
  updateAuthUi();
  document.getElementById("cartCount").innerText = "0";
  setMessage("Logged out");
}

async function loadCategories() {
  const res = await fetch("/api/categories");
  const data = await res.json();

  const container = document.getElementById("categories");
  container.innerHTML = "";

  data.categories.forEach(cat => {
    const btn = document.createElement("button");
    btn.className = "category";
    btn.innerText = cat;
    btn.onclick = () => {
      selectedCategory = cat;
      loadProducts();
    };
    container.appendChild(btn);
  });
}

async function loadProducts() {
  document.getElementById("cartPanel").classList.add("hidden");
  document.getElementById("ordersPanel").classList.add("hidden");

  const q = document.getElementById("searchInput").value;
  const params = new URLSearchParams();
  if (q) params.append("q", q);
  if (selectedCategory) params.append("category", selectedCategory);

  const res = await fetch("/api/products?" + params.toString());
  const data = await res.json();

  const container = document.getElementById("products");
  container.innerHTML = "";

  data.products.forEach(product => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <div>
        <img src="${product.image_url}" alt="${product.name}" />
        <h3>${product.name}</h3>
        <p>${product.description}</p>
        <span class="rating">★ ${product.rating}</span>
        <p>
          <span class="price">₹${product.price}</span>
          <span class="mrp">₹${product.mrp}</span>
          <span class="discount">${product.discount_percent}% off</span>
        </p>
        <small>Stock: ${product.stock}</small>
      </div>
      <button onclick="addToCart(${product.id})">Add to Cart</button>
    `;
    container.appendChild(card);
  });
}

async function addToCart(productId) {
  if (!token) {
    openAuth();
    return;
  }

  const res = await fetch("/api/cart", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({product_id: productId, quantity: 1})
  });

  const data = await res.json();

  if (!res.ok) {
    setMessage(data.detail || "Add to cart failed", "error");
    return;
  }

  setMessage("Added to cart");
  loadCartCount();
}

async function loadCartCount() {
  if (!token) return;

  const res = await fetch("/api/cart", {headers: authHeaders()});
  if (!res.ok) return;

  const data = await res.json();
  document.getElementById("cartCount").innerText = data.item_count;
}

async function showCart() {
  if (!token) {
    openAuth();
    return;
  }

  const res = await fetch("/api/cart", {headers: authHeaders()});
  const data = await res.json();

  const panel = document.getElementById("cartPanel");
  document.getElementById("ordersPanel").classList.add("hidden");
  panel.classList.remove("hidden");

  if (data.items.length === 0) {
    panel.innerHTML = "<h2>Your Cart</h2><p>Cart is empty.</p>";
    return;
  }

  let html = "<h2>Your Cart</h2>";
  data.items.forEach(item => {
    html += `
      <div class="cart-item">
        <img src="${item.product.image_url}" />
        <b>${item.product.name}</b>
        <p>₹${item.product.price} × ${item.quantity} = ₹${item.item_total}</p>
        <button onclick="changeQty(${item.id}, ${item.quantity + 1})">+</button>
        <button onclick="changeQty(${item.id}, ${Math.max(1, item.quantity - 1)})">-</button>
        <button onclick="removeCartItem(${item.id})">Remove</button>
      </div>
    `;
  });

  html += `<h3>Total: ₹${data.total_amount}</h3>`;
  html += `<button onclick="checkout()">Checkout</button>`;
  panel.innerHTML = html;
}

async function changeQty(cartItemId, quantity) {
  const res = await fetch("/api/cart/" + cartItemId, {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify({quantity})
  });

  const data = await res.json();
  if (!res.ok) {
    setMessage(data.detail || "Update failed", "error");
    return;
  }

  showCart();
  loadCartCount();
}

async function removeCartItem(cartItemId) {
  await fetch("/api/cart/" + cartItemId, {
    method: "DELETE",
    headers: authHeaders()
  });

  showCart();
  loadCartCount();
}

async function checkout() {
  const res = await fetch("/api/checkout", {
    method: "POST",
    headers: authHeaders()
  });

  const data = await res.json();
  if (!res.ok) {
    setMessage(data.detail || "Checkout failed", "error");
    return;
  }

  setMessage(`Order placed: ${data.order_number}`);
  loadProducts();
  showOrders();
  loadCartCount();
}

async function showOrders() {
  if (!token) {
    openAuth();
    return;
  }

  const res = await fetch("/api/orders", {headers: authHeaders()});
  const data = await res.json();

  const panel = document.getElementById("ordersPanel");
  document.getElementById("cartPanel").classList.add("hidden");
  panel.classList.remove("hidden");

  if (data.orders.length === 0) {
    panel.innerHTML = "<h2>Your Orders</h2><p>No orders yet.</p>";
    return;
  }

  let html = "<h2>Your Orders</h2>";
  data.orders.forEach(order => {
    html += `
      <div class="order-item">
        <h3>${order.order_number}</h3>
        <p>Status: ${order.status}</p>
        <p>Total: ₹${order.total_amount}</p>
        <small>${order.created_at}</small>
        <ul>
          ${order.items.map(i => `<li>${i.product_name} × ${i.quantity} - ₹${i.price}</li>`).join("")}
        </ul>
      </div>
    `;
  });

  panel.innerHTML = html;
}

updateAuthUi();
loadCategories();
loadProducts();
loadCartCount();
