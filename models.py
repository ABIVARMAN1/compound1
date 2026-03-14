from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    id       = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email    = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)          # hashed via bcrypt
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    scenarios = relationship("Scenario", back_populates="owner", cascade="all, delete")


class Scenario(Base):
    __tablename__ = "scenarios"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String, nullable=False)
    principal  = Column(Float, nullable=False)
    rate       = Column(Float, nullable=False)   # annual %, e.g. 8.0
    years      = Column(Integer, nullable=False)
    frequency  = Column(Integer, default=12)     # compounds per year
    result     = Column(Float, nullable=False)   # pre-computed final amount
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner   = relationship("User", back_populates="scenarios")
