# app/models/product.py
from sqlalchemy import Column, String, Text, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default="NEWID()")
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)           # Đã sửa Decimal → Numeric
    image_url = Column(String(500), nullable=True)
    category = Column(String(100), nullable=True)
    is_available = Column(Boolean, default=True)
    restaurant_id = Column(
        UNIQUEIDENTIFIER,
        ForeignKey("restaurants.id", ondelete="CASCADE"),
        nullable=False
    )
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    restaurant = relationship("Restaurant", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")