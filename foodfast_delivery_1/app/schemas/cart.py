# app/schemas/cart.py
from pydantic import BaseModel
from decimal import Decimal

class CartItemBase(BaseModel):
    product_id: str
    quantity: int

class CartItemCreate(CartItemBase):
    pass

class CartItemResponse(CartItemBase):
    id: str
    product_name: str
    price: Decimal
    image_url: str | None = None

    class Config:
        from_attributes = True