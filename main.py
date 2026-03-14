from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import bcrypt

import models, schemas
from database import engine, get_db

# Create all tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Finance App API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # tighten this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.responses import FileResponse

@app.get("/")
def read_root():
    return FileResponse("index.html")



# ── Helpers ───────────────────────────────────────────────────
def compute_compound(principal: float, rate: float, years: int, frequency: int) -> float:
    """A = P(1 + r/n)^(n*t)"""
    r = rate / 100
    return round(principal * (1 + r / frequency) ** (frequency * years), 2)

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())

def get_user_or_404(db: Session, user_id: int) -> models.User:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ── Auth routes ───────────────────────────────────────────────
@app.post("/auth/register", response_model=schemas.AuthResponse, status_code=201)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.query(models.User).filter(models.User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        username=payload.username,
        email=payload.email,
        password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "Registration successful", "user": user, "scenarios": []}


@app.post("/auth/login", response_model=schemas.AuthResponse)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return {"message": "Login successful", "user": user, "scenarios": user.scenarios}


# ── User routes ───────────────────────────────────────────────
@app.get("/users/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    return get_user_or_404(db, user_id)


# ── Scenario routes ───────────────────────────────────────────
@app.get("/users/{user_id}/scenarios", response_model=list[schemas.ScenarioOut])
def list_scenarios(user_id: int, db: Session = Depends(get_db)):
    get_user_or_404(db, user_id)
    return db.query(models.Scenario).filter(models.Scenario.user_id == user_id).all()


@app.post("/users/{user_id}/scenarios", response_model=schemas.ScenarioOut, status_code=201)
def create_scenario(user_id: int, payload: schemas.ScenarioCreate, db: Session = Depends(get_db)):
    get_user_or_404(db, user_id)
    result = compute_compound(payload.principal, payload.rate, payload.years, payload.frequency)
    scenario = models.Scenario(**payload.model_dump(), result=result, user_id=user_id)
    db.add(scenario)
    db.commit()
    db.refresh(scenario)
    return scenario


@app.delete("/users/{user_id}/scenarios/{scenario_id}", status_code=204)
def delete_scenario(user_id: int, scenario_id: int, db: Session = Depends(get_db)):
    scenario = (
        db.query(models.Scenario)
        .filter(models.Scenario.id == scenario_id, models.Scenario.user_id == user_id)
        .first()
    )
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    db.delete(scenario)
    db.commit()
