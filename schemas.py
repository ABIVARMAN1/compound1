from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime


# ── User schemas ──────────────────────────────────────────────
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Scenario schemas ──────────────────────────────────────────
class ScenarioCreate(BaseModel):
    name: str
    principal: float
    rate: float          # e.g. 8.0 for 8%
    years: int
    frequency: Optional[int] = 12

class ScenarioOut(BaseModel):
    id: int
    name: str
    principal: float
    rate: float
    years: int
    frequency: int
    result: float
    created_at: datetime

    class Config:
        from_attributes = True


# ── Auth response ─────────────────────────────────────────────
class AuthResponse(BaseModel):
    message: str
    user: UserOut
    scenarios: List[ScenarioOut] = []
