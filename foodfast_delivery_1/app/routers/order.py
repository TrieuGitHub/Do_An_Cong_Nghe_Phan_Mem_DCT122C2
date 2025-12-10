# app/routers/order.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from uuid import UUID
from datetime import datetime
import random
import string

from app.database.database import get_db
from app.models.user import User
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.drone import Drone
from app.models.payment import Payment
from app.schemas.order import OrderCreate, OrderOut
from app.utils.security import decode_token
from fastapi import Header

router = APIRouter(prefix="/api/v1/orders", tags=["Đặt hàng"])

def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)):
    token = authorization.removeprefix("Bearer ").strip()
    payload = decode_token(token)
    if not payload or not payload.get("sub"):
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
    user = db.get(User, UUID(payload["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="User không tồn tại")
    return user

def generate_order_code():
    return "FF" + ''.join(random.choices(string.digits, k=6))

@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(
    order_in: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not order_in.items:
        raise HTTPException(400, "Chưa chọn món ăn nào")

    # Kiểm tra tất cả sản phẩm có cùng restaurant_id không
    product_ids = [item.product_id for item in order_in.items]
    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    if len(products) != len(product_ids):
        raise HTTPException(404, "Có sản phẩm không tồn tại")

    restaurant_ids = {p.restaurant_id for p in products}
    if len(restaurant_ids) > 1 or order_in.restaurant_id not in restaurant_ids:
        raise HTTPException(400, "Tất cả món phải cùng một nhà hàng")

    # Tính tổng tiền
    total_amount = sum(
        next(p.price for p in products if p.id == item.product_id) * item.quantity
        for item in order_in.items
    )

    # Chọn Drone nếu cần
    drone = None
    if order_in.delivery_type == "drone":
        drone = db.query(Drone).filter(Drone.status == "idle").first()
        if not drone:
            raise HTTPException(400, "Hiện tại không có Drone nào rảnh. Vui lòng chọn giao thường!")

    # Tạo đơn hàng
    order = Order(
        user_id=current_user.id,
        restaurant_id=order_in.restaurant_id,
        total_amount=total_amount,
        status="pending",
        delivery_address=order_in.delivery_address,
        customer_notes=order_in.customer_notes,
        delivery_type=order_in.delivery_type,
        drone_id=drone.id if drone else None,
        order_code=generate_order_code()
    )
    db.add(order)
    db.flush()  # để lấy order.id

    # Tạo các món trong đơn
    for item in order_in.items:
        product = next(p for p in products if p.id == item.product_id)
        db.add(OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item.quantity,
            price_at_time=product.price
        ))

    # Tạo thanh toán (giả lập thành công)
    db.add(Payment(
        order_id=order.id,
        amount=total_amount,
        status="success",
        payment_method="cod"
    ))

    # Cập nhật trạng thái Drone
    if drone:
        drone.status = "flying"
        drone.current_location = f"Đang bay đến {order_in.delivery_address[:30]}..."

    db.commit()

    return order
