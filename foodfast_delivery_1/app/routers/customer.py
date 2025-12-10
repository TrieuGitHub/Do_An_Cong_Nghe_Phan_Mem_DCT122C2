# app/routers/customer.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import List, Optional
import uuid

from app.database.database import get_db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.product import Product
from app.schemas.user import UserOut
from app.utils.security import decode_token
from fastapi import Header

router = APIRouter(prefix="/api/v1/customer", tags=["Khách hàng"])

# Xác thực người dùng (cả user và admin đều được xem)
def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)):
    token = authorization.removeprefix("Bearer ").strip()
    payload = decode_token(token)
    if not payload:
        raise HTTPException(401, "Token không hợp lệ")
    user = db.get(User, uuid.UUID(payload["sub"]))
    if not user:
        raise HTTPException(404, "User không tồn tại")
    return user

# ================== 1. XEM & TÌM KIẾM NHÀ HÀNG ==================
@router.get("/restaurants")
def get_restaurants(
    search: Optional[str] = Query(None, description="Tìm kiếm theo tên nhà hàng"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Restaurant).filter(Restaurant.is_active == True)
    if search:
        query = query.filter(Restaurant.name.ilike(f"%{search}%"))
    restaurants = query.offset(skip).limit(limit).all()
    
    result = []
    for r in restaurants:
        result.append({
            "id": r.id,
            "name": r.name,
            "address": r.address,
            "phone": r.phone,
            "total_products": db.query(Product).filter(Product.restaurant_id == r.id, Product.is_available == True).count()
        })
    return result

# ================== 2. XEM & TÌM KIẾM SẢN PHẨM THEO NHÀ HÀNG ==================
@router.get("/restaurants/{restaurant_id}/products")
def get_products_by_restaurant(
    restaurant_id: uuid.UUID,
    search: Optional[str] = Query(None, description="Tìm kiếm món ăn"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Kiểm tra nhà hàng tồn tại và đang hoạt động
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant or not restaurant.is_active:
        raise HTTPException(404, "Nhà hàng không tồn tại hoặc tạm đóng")

    query = db.query(Product).filter(
        Product.restaurant_id == restaurant_id,
        Product.is_available == True
    )
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    products = query.offset(skip).limit(limit).all()

    result = []
    for p in products:
        result.append({
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": float(p.price),
            "image_url": p.image_url,
            "category": p.category
        })
    return {
        "restaurant_name": restaurant.name,
        "total_products": len(result),
        "products": result
    }