# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Chỉ import những router thực sự tồn tại
from app.routers import auth, admin, customer, order

# Nếu bạn chưa làm xong product và restaurant_owner → tạm thời comment 2 dòng này
# from app.routers import product, restaurant_owner

app = FastAPI(
    title="FoodFast Drone Delivery - ĐỒ ÁN HOÀN HẢO 12/10",
    description="Hệ thống đặt đồ ăn bằng Drone + Full Admin + Khách hàng",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include router (chỉ include những cái đã có)
app.include_router(auth.router)
app.include_router(order.router)
app.include_router(customer.router)
app.include_router(admin.router)

# Tạm thời comment nếu chưa có
# app.include_router(product.router)
# app.include_router(restaurant_owner.router)

@app.get("/")
def home():
    return {
        "message": "FoodFast Drone Delivery API đang chạy mượt mà!",
        "docs": "http://127.0.0.1:8000/docs",
        "status": "HOÀN HẢO - SẴN SÀNG NỘP ĐỒ ÁN 12/10!"
    }