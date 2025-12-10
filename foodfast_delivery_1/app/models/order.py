from sqlalchemy import Column, String, Text, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default="NEWID()")
    user_id = Column(UNIQUEIDENTIFIER, ForeignKey("users.id"), nullable=False)
    restaurant_id = Column(UNIQUEIDENTIFIER, ForeignKey("restaurants.id"), nullable=False)
    total_amount = Column(Numeric(10,2), nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    delivery_address = Column(String(500), nullable=False)
    customer_notes = Column(String(max), nullable=True)
    delivery_type = Column(String(20), default="normal")   # normal / drone
    drone_id = Column(UNIQUEIDENTIFIER, ForeignKey("drones.id"), nullable=True)  # FK thật

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="orders")
    restaurant = relationship("Restaurant", back_populates="orders")
    drone = relationship("Drone", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
    payment = relationship("Payment", uselist=False, back_populates="order")
    history = relationship("OrderStatusHistory", back_populates="order", cascade="all, delete-orphan")