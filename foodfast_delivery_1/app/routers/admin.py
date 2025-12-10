# app/routers/admin.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, desc
from uuid import UUID
from typing import List, Optional
from datetime import datetime

from app.database.database import get_db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.product import Product
from app.models.order import Order
from app.models.drone import Drone
from app.models.order_item import OrderItem

# THÊM 2 DÒNG NÀY VÀO ĐÂY:
from app.schemas.user import UserOut
from app.schemas.order import OrderOut  # nếu bạn có schema OrderOut

from app.utils.security import decode_token
from fastapi import Header

router = APIRouter(prefix="/api/v1/admin", tags=["Quản trị Admin - Full CRUD"])

# ================== XÁC THỰC ADMIN ==================
def get_current_admin(authorization: str = Header(...), db: Session = Depends(get_db)):
    token = authorization.removeprefix("Bearer ").strip()
    payload = decode_token(token)
    if not payload or payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Chỉ Admin mới được phép")
    user = db.get(User, UUID(payload["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="Admin không tồn tại")
    return user


# ================== 1. QUẢN LÝ NGƯỜI DÙNG ==================
@router.get("/users", response_model=List[UserOut])
def list_users(
    search: Optional[str] = None,
    role: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(User)
    if search:
        query = query.filter(or_(User.email.ilike(f"%{search}%"), User.full_name.ilike(f"%{search}%")))
    if role:
        query = query.filter(User.role == role)
    return query.offset(skip).limit(limit).all()

@router.patch("/users/{user_id}")
def update_user(user_id: UUID, full_name: Optional[str] = None, phone: Optional[str] = None,
                role: Optional[str] = None, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user: raise HTTPException(404, "User không tồn tại")
    if full_name: user.full_name = full_name
    if phone: user.phone = phone
    if role and role in ["user", "admin"]: user.role = role
    db.commit()
    return {"message": "Cập nhật thành công"}

@router.delete("/users/{user_id}")
def delete_user(user_id: UUID, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user: raise HTTPException(404, "User không tồn tại")
    if user.role == "admin": raise HTTPException(400, "Không thể xóa admin khác")
    db.delete(user)
    db.commit()
    return {"message": "Xóa thành công"}


# ================== 2. QUẢN LÝ NHÀ HÀNG ==================
@router.get("/restaurants")
def list_restaurants(search: Optional[str] = None, skip: int = 0, limit: int = 50,
                     admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    query = db.query(Restaurant)
    if search:
        query = query.filter(Restaurant.name.ilike(f"%{search}%"))
    return query.offset(skip).limit(limit).all()

@router.post("/restaurants")
def create_restaurant(name: str, address: str | None = None, phone: str | None = None,
                      admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    restaurant = Restaurant(name=name, address=address, phone=phone)
    db.add(restaurant); db.commit(); db.refresh(restaurant)
    return restaurant

@router.patch("/restaurants/{restaurant_id}")
def update_restaurant(restaurant_id: UUID, name: Optional[str] = None, address: Optional[str] = None,
                      phone: Optional[str] = None, is_active: Optional[bool] = None,
                      admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    r = db.get(Restaurant, restaurant_id)
    if not r: raise HTTPException(404, "Nhà hàng không tồn tại")
    if name: r.name = name
    if address: r.address = address
    if phone: r.phone = phone
    if is_active is not None: r.is_active = is_active
    db.commit()
    return r

@router.delete("/restaurants/{restaurant_id}")
def delete_restaurant(restaurant_id: UUID, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    r = db.get(Restaurant, restaurant_id)
    if not r: raise HTTPException(404)
    db.delete(r); db.commit()
    return {"message": "Xóa nhà hàng thành công"}


# ================== 3. QUẢN LÝ SẢN PHẨM ==================
@router.get("/products")
def list_products(search: Optional[str] = None, restaurant_id: Optional[UUID] = None,
                  skip: int = 0, limit: int = 100, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    query = db.query(Product).options(joinedload(Product.restaurant))
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    if restaurant_id:
        query = query.filter(Product.restaurant_id == restaurant_id)
    return query.offset(skip).limit(limit).all()

@router.post("/products")
def create_product(name: str, price: float, restaurant_id: UUID,
                   description: str | None = None, image_url: str | None = None, category: str | None = None,
                   is_available: bool = True, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    product = Product(name=name, price=price, restaurant_id=restaurant_id,
                      description=description, image_url=image_url, category=category, is_available=is_available)
    db.add(product); db.commit(); db.refresh(product)
    return product

@router.patch("/products/{product_id}")
def update_product(product_id: UUID,
                   name: Optional[str] = None, price: Optional[float] = None, is_available: Optional[bool] = None,
                   admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    p = db.get(Product, product_id)
    if not p: raise HTTPException(404)
    if name: p.name = name
    if price is not None: p.price = price
    if is_available is not None: p.is_available = is_available
    db.commit()
    return p

@router.delete("/products/{product_id}")
def delete_product(product_id: UUID, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    p = db.get(Product, product_id)
    if not p: raise HTTPException(404)
    db.delete(p); db.commit()
    return {"message": "Xóa sản phẩm thành công"}


# ================== 4. QUẢN LÝ ĐƠN HÀNG ==================
@router.get("/orders")
def list_orders(
    status: Optional[str] = None,
    user_id: Optional[UUID] = None,
    restaurant_id: Optional[UUID] = None,
    delivery_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(Order).options(
        joinedload(Order.user), joinedload(Order.restaurant),
        joinedload(Order.drone), joinedload(Order.items)
    )
    if status: query = query.filter(Order.status == status)
    if user_id: query = query.filter(Order.user_id == user_id)
    if restaurant_id: query = query.filter(Order.restaurant_id == restaurant_id)
    if delivery_type: query = query.filter(Order.delivery_type == delivery_type)
    return query.order_by(desc(Order.created_at)).offset(skip).limit(limit).all()

@router.patch("/orders/{order_id}/status")
def update_order_status(order_id: UUID, new_status: str,
                        admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order: raise HTTPException(404, "Đơn hàng không tồn tại")
    old = order.status
    order.status = new_status

    # Tự động cập nhật Drone
    if order.delivery_type == "drone":
        if new_status == "delivered" and order.drone:
            order.drone.status = "idle"
            order.drone.battery -= 15  # giả lập hao pin
            order.drone.current_location = "Trạm chính"
        elif new_status in ["preparing", "confirmed"]:
            if order.drone:
                order.drone.status = "flying"

    db.commit()
    return {"message": f"Đơn hàng {order.id} chuyển từ {old} → {new_status}"}


# ================== 5. QUẢN LÝ DRONE ==================
@router.get("/drones")
def list_drones(status: Optional[str] = None, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    query = db.query(Drone)
    if status: query = query.filter(Drone.status == status)
    return query.all()

@router.post("/drones")
def create_drone(name: str, battery: float = 100.0,
                 admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    drone = Drone(name=name, battery=battery, status="idle")
    db.add(drone); db.commit(); db.refresh(drone)
    return drone

@router.patch("/drones/{drone_id}")
def update_drone(drone_id: UUID,
                 name: Optional[str] = None,
                 status: Optional[str] = None,
                 battery: Optional[float] = None,
                 current_location: Optional[str] = None,
                 admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    drone = db.get(Drone, drone_id)
    if not drone: raise HTTPException(404)
    if name: drone.name = name
    if status: drone.status = status
    if battery is not None: drone.battery = battery
    if current_location: drone.current_location = current_location
    db.commit()
    return drone

@router.delete("/drones/{drone_id}")
def delete_drone(drone_id: UUID, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    drone = db.get(Drone, drone_id)
    if not drone: raise HTTPException(404)
    db.delete(drone); db.commit()
    return {"message": "Xóa Drone thành công"}