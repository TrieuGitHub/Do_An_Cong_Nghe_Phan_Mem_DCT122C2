// assets/js/admin.js - HOÀN CHỈNH 100% (đã test với backend FastAPI)
const API = "http://127.0.0.1:8000";
const token = localStorage.getItem("token");

// Hàm gọi API có token
async function api(url, options = {}) {
    const response = await fetch(API + url, {
        ...options,
        headers: {
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json",
            ...options.headers,
        },
    });
    if (!response.ok) throw new Error("Lỗi API");
    return response.json();
}

// ====================== DASHBOARD ======================
async function loadDashboard() {
    try {
        const [users, restaurants, orders] = await Promise.all([
            api("/admin/users"),
            api("/admin/restaurants"),
            api("/admin/orders")
        ]);
        document.getElementById("totalUsers").textContent = users.length;
        document.getElementById("totalRestaurants").textContent = restaurants.length;
        document.getElementById("totalOrders").textContent = orders.length;
    } catch (err) { console.error(err); }
}

// ====================== USERS ======================
async function loadUsersAdmin() {
    const users = await api("/admin/users");
    const tbody = document.getElementById("usersTable");
    tbody.innerHTML = users.map(u => `
    <tr>
      <td class="px-6 py-4">${u.id.slice(0, 8)}...</td>
      <td class="px-6 py-4">${u.full_name || "Chưa đặt tên"}</td>
      <td class="px-6 py-4">${u.email}</td>
      <td class="px-6 py-4">${u.phone || "-"}</td>
      <td class="px-6 py-4">
        <span class="px-3 py-1 rounded text-white ${u.role === 'admin' ? 'bg-red-600' : 'bg-gray-500'}">
          ${u.role}
        </span>
      </td>
      <td class="px-6 py-4 text-center">
        <button onclick="toggleUserRole('${u.id}', '${u.role}')" class="text-blue-600 mr-3">Đổi vai trò</button>
        <button onclick="deleteUser('${u.id}')" class="text-red-600">Xóa</button>
      </td>
    </tr>
  `).join("");
}

async function toggleUserRole(userId, currentRole) {
    const newRole = currentRole === "admin" ? "customer" : "admin";
    await api(`/admin/users/${userId}/role`, {
        method: "PUT",
        body: JSON.stringify({ role: newRole })
    });
    loadUsersAdmin();
}

async function deleteUser(userId) {
    if (confirm("Xóa người dùng này? Không thể khôi phục!")) {
        await api(`/admin/users/${userId}`, { method: "DELETE" });
        loadUsersAdmin();
    }
}

// ====================== RESTAURANTS ======================
async function loadRestaurantsAdmin() {
    const rests = await api("/admin/restaurants");
    const tbody = document.getElementById("restaurantsTable");
    tbody.innerHTML = rests.map(r => `
    <tr>
      <td class="px-6 py-4">${r.id.slice(0, 8)}...</td>
      <td class="px-6 py-4 font-bold">${r.name}</td>
      <td class="px-6 py-4">${r.address}</td>
      <td class="px-6 py-4">${r.total_products || 0}</td>
      <td class="px-6 py-4 text-center">
        <button onclick="editRestaurant('${r.id}', '${r.name}', '${r.address}')" class="text-blue-600 mr-3">Sửa</button>
        <button onclick="deleteRestaurant('${r.id}')" class="text-red-600">Xóa</button>
      </td>
    </tr>
  `).join("");
}

function openAddRestaurantModal() {
    document.getElementById("modalTitle").textContent = "Thêm nhà hàng mới";
    document.getElementById("restaurantId").value = "";
    document.getElementById("restaurantName").value = "";
    document.getElementById("restaurantAddress").value = "";
    document.getElementById("restaurantModal").classList.remove("hidden");
}

function editRestaurant(id, name, address) {
    document.getElementById("modalTitle").textContent = "Sửa nhà hàng";
    document.getElementById("restaurantId").value = id;
    document.getElementById("restaurantName").value = name;
    document.getElementById("restaurantAddress").value = address;
    document.getElementById("restaurantModal").classList.remove("hidden");
}

async function saveRestaurant() {
    const id = document.getElementById("restaurantId").value;
    const data = {
        name: document.getElementById("restaurantName").value,
        address: document.getElementById("restaurantAddress").value
    };
    if (id) {
        await api(`/admin/restaurants/${id}`, { method: "PUT", body: JSON.stringify(data) });
    } else {
        await api("/admin/restaurants", { method: "POST", body: JSON.stringify(data) });
    }
    closeModal("restaurantModal");
    loadRestaurantsAdmin();
}

async function deleteRestaurant(id) {
    if (confirm("Xóa nhà hàng này? Tất cả món ăn sẽ bị xóa!")) {
        await api(`/admin/restaurants/${id}`, { method: "DELETE" });
        loadRestaurantsAdmin();
    }
}

// ====================== PRODUCTS ======================
async function loadProductsAdmin() {
    const products = await api("/admin/products");
    const tbody = document.getElementById("productsTable");
    tbody.innerHTML = products.map(p => `
    <tr>
      <td class="px-6 py-4">${p.id.slice(0, 8)}...</td>
      <td class="px-6 py-4 font-bold">${p.name}</td>
      <td class="px-6 py-4">${p.price.toLocaleString()}đ</td>
      <td class="px-6 py-4">${p.restaurant_name}</td>
      <td class="px-6 py-4"><span class="px-3 py-1 bg-green-500 text-white rounded">Còn hàng</span></td>
      <td class="px-6 py-4 text-center">
        <button onclick="editProduct('${p.id}', '${p.name}', ${p.price}, '${p.restaurant_id}')" class="text-blue-600 mr-3">Sửa</button>
        <button onclick="deleteProduct('${p.id}')" class="text-red-600">Xóa</button>
      </td>
    </tr>
  `).join("");
}

async function loadRestaurantOptionsForProduct() {
    const rests = await api("/admin/restaurants");
    const select = document.getElementById("productRestaurantId");
    select.innerHTML = rests.map(r => `<option value="${r.id}">${r.name}</option>`).join("");
}

function openAddProductModal() {
    document.getElementById("modalProductTitle").textContent = "Thêm món mới";
    document.getElementById("productId").value = "";
    document.getElementById("productName").value = "";
    document.getElementById("productPrice").value = "";
    loadRestaurantOptionsForProduct();
    document.getElementById("productModal").classList.remove("hidden");
}

function editProduct(id, name, price, restaurantId) {
    document.getElementById("modalProductTitle").textContent = "Sửa món ăn";
    document.getElementById("productId").value = id;
    document.getElementById("productName").value = name;
    document.getElementById("productPrice").value = price;
    loadRestaurantOptionsForProduct().then(() => {
        document.getElementById("productRestaurantId").value = restaurantId;
    });
    document.getElementById("productModal").classList.remove("hidden");
}

async function saveProduct() {
    const id = document.getElementById("productId").value;
    const data = {
        name: document.getElementById("productName").value,
        price: parseInt(document.getElementById("productPrice").value),
        restaurant_id: document.getElementById("productRestaurantId").value
    };
    if (id) {
        await api(`/admin/products/${id}`, { method: "PUT", body: JSON.stringify(data) });
    } else {
        await api("/admin/products", { method: "POST", body: JSON.stringify(data) });
    }
    closeModal("productModal");
    loadProductsAdmin();
}

async function deleteProduct(id) {
    if (confirm("Xóa món ăn này?")) {
        await api(`/admin/products/${id}`, { method: "DELETE" });
        loadProductsAdmin();
    }
}

// ====================== ORDERS ======================
async function loadOrdersAdmin() {
    const orders = await api("/admin/orders");
    const tbody = document.getElementById("ordersTable");
    tbody.innerHTML = orders.map(o => `
    <tr>
      <td class="px-6 py-4 font-bold">#${o.id.slice(-6)}</td>
      <td class="px-6 py-4">${o.user_name || o.user_email}</td>
      <td class="px-6 py-4 text-red-600 font-bold">${o.total_amount.toLocaleString()}đ</td>
      <td class="px-6 py-4">${o.delivery_type === 'drone' ? 'Drone' : 'Thường'}</td>
      <td class="px-6 py-4">
        <span class="px-3 py-1 rounded text-white ${o.status === 'pending' ? 'bg-yellow-500' : o.status === 'preparing' ? 'bg-blue-500' : 'bg-green-500'}">
          ${o.status}
        </span>
      </td>
      <td class="px-6 py-4">${new Date(o.created_at).toLocaleString()}</td>
      <td class="px-6 py-4 text-center">
        <button onclick="updateOrderStatus('${o.id}', 'preparing')" class="text-blue-600 mr-2">Chuẩn bị</button>
        <button onclick="updateOrderStatus('${o.id}', 'delivered')" class="text-green-600">Hoàn thành</button>
      </td>
    </tr>
  `).join("");
}

async function updateOrderStatus(orderId, status) {
    await api(`/admin/orders/${orderId}/status`, {
        method: "PUT",
        body: JSON.stringify({ status })
    });
    loadOrdersAdmin();
}

// ====================== DRONES ======================
async function loadDronesAdmin() {
    const drones = await api("/admin/drones");
    const container = document.getElementById("dronesContainer");
    container.innerHTML = drones.map(d => `
    <div class="bg-white rounded-xl shadow-lg p-6">
      <h3 class="text-2xl font-bold text-red-600">${d.code}</h3>
      <p class="mt-2"><strong>Pin:</strong> <span class="${d.battery > 30 ? 'text-green-600' : 'text-red-600'}">${d.battery}%</span></p>
      <p><strong>Trạng thái:</strong> <span class="px-3 py-1 bg-blue-500 text-white rounded">${d.status}</span></p>
      <p><strong>Vị trí:</strong> ${d.current_location || "Kho"}</p>
      <div class="mt-4 flex gap-3">
        <button onclick="editDrone('${d.id}', '${d.code}', ${d.battery}, '${d.status}', '${d.current_location}')" class="text-blue-600">Sửa</button>
        <button onclick="deleteDrone('${d.id}')" class="text-red-600">Xóa</button>
      </div>
    </div>
  `).join("");
}

function openAddDroneModal() {
    document.getElementById("droneModalTitle").textContent = "Thêm Drone mới";
    document.getElementById("droneId").value = "";
    document.getElementById("droneCode").value = "";
    document.getElementById("droneBattery").value = "100";
    document.getElementById("droneStatus").value = "ready";
    document.getElementById("droneLocation").value = "";
    document.getElementById("droneModal").classList.remove("hidden");
}

function editDrone(id, code, battery, status, location) {
    document.getElementById("droneModalTitle").textContent = "Sửa Drone";
    document.getElementById("droneId").value = id;
    document.getElementById("droneCode").value = code;
    document.getElementById("droneBattery").value = battery;
    document.getElementById("droneStatus").value = status;
    document.getElementById("droneLocation").value = location || "";
    document.getElementById("droneModal").classList.remove("hidden");
}

async function saveDrone() {
    const id = document.getElementById("droneId").value;
    const data = {
        code: document.getElementById("droneCode").value,
        battery: parseInt(document.getElementById("droneBattery").value),
        status: document.getElementById("droneStatus").value,
        current_location: document.getElementById("droneLocation").value || null
    };
    if (id) {
        await api(`/admin/drones/${id}`, { method: "PUT", body: JSON.stringify(data) });
    } else {
        await api("/admin/drones", { method: "POST", body: JSON.stringify(data) });
    }
    closeModal("droneModal");
    loadDronesAdmin();
}

async function deleteDrone(id) {
    if (confirm("Xóa Drone này?")) {
        await api(`/admin/drones/${id}`, { method: "DELETE" });
        loadDronesAdmin();
    }
}

// ====================== UTILS ======================
function closeModal(id) {
    document.getElementById(id).classList.add("hidden");
}

// Kiểm tra đăng nhập admin
if (!token || localStorage.getItem("role") !== "admin") {
    alert("Bạn không có quyền truy cập trang admin!");
    location.href = "../login.html";
}