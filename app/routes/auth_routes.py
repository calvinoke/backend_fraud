from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from datetime import timedelta
from pydantic import BaseModel
from ..database.db import engine
from ..database.models import users_table
from ..core.security import hash_password, verify_password, create_access_token, get_current_user
from ..core.config import ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()

# ============================
# Pydantic model for Register
# ============================
class RegisterRequest(BaseModel):
    username: str
    password: str

# ============================
# 1. REGISTER USER
# ============================
@router.post("/register")
def register(request: RegisterRequest):
    hashed_pw = hash_password(request.password)
    try:
        with engine.connect() as conn:
            conn.execute(users_table.insert().values(
                username=request.username,
                hashed_password=hashed_pw
            ))
            conn.commit()
        return {"message": "User registered successfully"}
    except Exception:
        raise HTTPException(status_code=400, detail="Username may already exist")

# ============================
# 2. LOGIN USER
# ============================
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    with engine.connect() as conn:
        user = conn.execute(
            select(users_table).where(users_table.c.username == form_data.username)
        ).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(
        {"sub": form_data.username},
        timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": access_token, "token_type": "bearer"}

# ============================
# 3. GET CURRENT USER
# ============================
@router.get("/me")
def read_current_user(current_user: str = Depends(get_current_user)):
    # Returns the username extracted from the JWT token
    return {"username": current_user}