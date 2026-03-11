from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass

class Room(Base):
    __tablename__ = "rooms"

    id             = Column(Integer, primary_key=True, index=True)
    room_number    = Column(String(10), unique=True, nullable=False)
    floor          = Column(Integer, nullable=False)
    room_type      = Column(String(20), nullable=False)
    status         = Column(String(20), nullable=False, default="vacant")
    priority_score = Column(Float, default=0.0)
    checkout_time  = Column(DateTime, nullable=True)
    is_stay        = Column(Boolean, nullable=False, default=False)
    is_vip         = Column(Boolean, nullable=False, default=False)
    assigned_to    = Column(String(50), nullable=True)
    notes          = Column(String(255), nullable=True)
    updated_at     = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
