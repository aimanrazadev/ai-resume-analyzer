from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas.auth import LoginRequest, SignupRequest
from ..services.auth_service import login_user, signup_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# Creates a recruiter or candidate account from a validated signup request.
@router.post("/signup")
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    return signup_user(db, email=payload.email, password=payload.password, role=payload.role, name=payload.name)


# Authenticates a user and returns the role-bearing access token.
@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    return login_user(db, email=payload.email, password=payload.password, role=payload.role)
