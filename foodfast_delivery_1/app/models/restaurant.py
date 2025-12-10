from sqlalchemy import Column, String, Text, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default="NEWID()")
    name = Column(String(255), nullable=False)
    address = Column(String(500), nullable=True)
    phone = Column(String(15), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    products = relationship("Product", back_populates="restaurant")
    orders = relationship("Order", back_populates="restaurant")