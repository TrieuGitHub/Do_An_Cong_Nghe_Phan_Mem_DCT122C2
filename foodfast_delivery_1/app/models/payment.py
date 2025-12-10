from sqlalchemy import Column, String, Text, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class Payment(Base):
    __tablename__ = "payments"

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default="NEWID()")
    order_id = Column(UNIQUEIDENTIFIER, ForeignKey("orders.id"), nullable=False)
    amount = Column(Numeric(10,2), nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    payment_method = Column(String(50), nullable=False)
    transaction_id = Column(String(255), nullable=True)
    payment_details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    order = relationship("Order", back_populates="payment")