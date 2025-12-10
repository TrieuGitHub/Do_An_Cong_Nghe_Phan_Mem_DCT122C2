# app/schemas/order.py
from pydantic import BaseModel
from typing import List
import uuid
from decimal import Decimal

class OrderItemCreate(BaseModel):
    product_id: uuid.UUID
    quantity: int = 1

class OrderCreate(BaseModel):
    restaurant_id: uuid.UUID                    # bắt buộc chọn 1 nhà hàng
    items: List[OrderItemCreate] = []           # danh sách món
    delivery_address: str
    customer_notes: str | None = None
    delivery_type: str = "normal"               # "normal" hoặc "drone"

class OrderOut(BaseModel):
    id: uuid.UUID
    order_code: str | None = None
    total_amount: Decimal
    status: str
    delivery_type: str
    drone_name: str | None = None
    delivery_address: str
    created_at: str

    class Config:
        from_attributes = True