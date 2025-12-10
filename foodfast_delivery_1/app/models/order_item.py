from sqlalchemy import Column, String, Text, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default="NEWID()")
    order_id = Column(UNIQUEIDENTIFIER, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(UNIQUEIDENTIFIER, ForeignKey("products.id"), nullable=False)
    quantity = Column(Numeric, nullable=False)
    price_at_time = Column(Numeric(10,2), nullable=False)
    item_notes = Column(String(500), nullable=True)

    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")