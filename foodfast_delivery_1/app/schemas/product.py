# app/schemas/product.py
from pydantic import BaseModel
from decimal import Decimal
from typing import Optional

class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: Decimal
    image_url: Optional[str] = None
    category: Optional[str] = None
    is_available: bool = True

class ProductCreate(ProductBase):
    restaurant_id: str

class ProductResponse(ProductBase):
    id: str
    restaurant_id: str

    class Config:
        from_attributes = True