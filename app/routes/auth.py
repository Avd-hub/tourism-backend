import random
import string
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models import models
from app.schemas import schemas
from app.auth import auth_handler

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

def generate_ref_code(length=8):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

@router.post("/register", response_model=schemas.UserResponse)
def register(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    db_user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pwd = auth_handler.get_password_hash(user_data.password)
    
    # Process referral if present
    referred_by_user = None
    if user_data.referral_code:
        referred_by_user = db.query(models.User).filter(models.User.referral_code == user_data.referral_code).first()
        
    new_user = models.User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hashed_pwd,
        role=user_data.role if user_data.role in ["Customer", "Agent", "Admin"] else "Customer",
        referral_code=generate_ref_code(),
        referred_by=user_data.referral_code if referred_by_user else None,
        loyalty_points=100 if referred_by_user else 50, # Bonus points for using referral
        is_verified=False
    )
    
    if referred_by_user:
        # Give points to referrer too
        referred_by_user.loyalty_points += 150
        db.add(referred_by_user)
        
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Log activity
    log = models.ActivityLog(action="REGISTER", details=f"User {new_user.email} registered.")
    db.add(log)
    db.commit()
    
    return new_user

@router.post("/login", response_model=schemas.Token)
def login(login_data: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == login_data.email).first()
    if not db_user or not auth_handler.verify_password(login_data.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    access_token = auth_handler.create_access_token(data={"sub": db_user.email})
    
    # Log activity
    log = models.ActivityLog(action="LOGIN", details=f"User {db_user.email} logged in.")
    db.add(log)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": db_user.role,
        "user_name": db_user.name
    }

@router.post("/send-otp")
def send_otp(email: str):
    # Simulated email verification / OTP flow
    otp = str(random.randint(100000, 999999))
    # We will log OTP to stdout/logs, representing a real background task
    print(f"[{datetime.datetime.now()}] MOCK EMAIL: OTP for {email} is {otp}")
    return {"message": "OTP sent successfully (Simulated)", "otp": otp}

@router.post("/verify-otp")
def verify_otp(email: str, otp: str, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == email).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_user.is_verified = True
    db.commit()
    return {"message": "OTP verified successfully. Account is active."}

@router.get("/profile", response_model=schemas.UserResponse)
def get_profile(current_user: models.User = Depends(auth_handler.get_current_user)):
    return current_user

@router.put("/profile", response_model=schemas.UserResponse)
def update_profile(updated_data: schemas.UserBase, current_user: models.User = Depends(auth_handler.get_current_user), db: Session = Depends(get_db)):
    current_user.name = updated_data.name
    current_user.role = updated_data.role if updated_data.role in ["Customer", "Agent", "Admin"] else current_user.role
    db.commit()
    db.refresh(current_user)
    return current_user

@router.post("/support", response_model=schemas.SupportTicketResponse)
def create_support_ticket(ticket: schemas.SupportTicketCreate, current_user: models.User = Depends(auth_handler.get_current_user), db: Session = Depends(get_db)):
    new_ticket = models.SupportTicket(
        user_id=current_user.id,
        subject=ticket.subject,
        message=ticket.message,
        status="Open"
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    return new_ticket

@router.get("/support", response_model=list[schemas.SupportTicketResponse])
def get_user_support_tickets(current_user: models.User = Depends(auth_handler.get_current_user), db: Session = Depends(get_db)):
    return db.query(models.SupportTicket).filter(models.SupportTicket.user_id == current_user.id).all()
import datetime
