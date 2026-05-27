from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Listing(Base):
    __tablename__ = "listings"

    id = Column(String(36), primary_key=True)
    category = Column(String(50), nullable=False)
    title = Column(JSONB, nullable=False)
    description = Column(JSONB, nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    is_negotiable = Column(Boolean, default=False)
    location = Column(Geometry("POINT", srid=4326), nullable=True)
    address = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_fields = Column(JSONB, default={})
