from sqlalchemy import Column, String, Text, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class Drone(Base):
    __tablename__ = "drones"

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default="NEWID()")
    name = Column(String(50), nullable=False)
    status = Column(String(20), default="idle")
    battery = Column(Numeric(5,2), default=100.00)
    current_location = Column(String(100), default="Trạm chính")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    orders = relationship("Order", back_populates="drone")