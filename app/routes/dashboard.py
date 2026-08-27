from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.database.connection import get_db
from app.models import models
from app.schemas import schemas
from app.auth import auth_handler

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/analytics")
def get_admin_analytics(
    admin: models.User = Depends(auth_handler.get_current_admin),
    db: Session = Depends(get_db)
):
    total_users = db.query(models.User).count()
    total_packages = db.query(models.Package).count()
    total_bookings = db.query(models.Booking).count()
    
    # Revenue calculations
    payments = db.query(models.Payment).filter(models.Payment.payment_status == "Success").all()
    total_revenue = sum(p.amount for p in payments)
    
    # Bookings by category
    bookings = db.query(models.Booking).all()
    category_counts = {}
    for b in bookings:
        pkg = db.query(models.Package).filter(models.Package.id == b.package_id).first()
        if pkg:
            category_counts[pkg.category] = category_counts.get(pkg.category, 0) + 1

    # Recent activity logs
    logs = db.query(models.ActivityLog).order_by(models.ActivityLog.timestamp.desc()).limit(10).all()
    serialized_logs = [{"action": l.action, "details": l.details, "timestamp": l.timestamp} for l in logs]

    return {
        "stats": {
            "total_users": total_users,
            "total_packages": total_packages,
            "total_bookings": total_bookings,
            "total_revenue": total_revenue
        },
        "bookings_by_category": category_counts,
        "recent_activity": serialized_logs
    }

@router.get("/users", response_model=List[schemas.UserResponse])
def get_all_users(
    admin: models.User = Depends(auth_handler.get_current_admin),
    db: Session = Depends(get_db)
):
    return db.query(models.User).all()

# Manage coupons
@router.post("/coupons", response_model=schemas.CouponResponse)
def create_coupon(
    coupon: schemas.CouponBase,
    admin: models.User = Depends(auth_handler.get_current_admin),
    db: Session = Depends(get_db)
):
    # Check if coupon code already exists
    existing = db.query(models.Coupon).filter(models.Coupon.code == coupon.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Coupon code already exists")
        
    new_coupon = models.Coupon(**coupon.model_dump())
    db.add(new_coupon)
    db.commit()
    db.refresh(new_coupon)
    return new_coupon

@router.get("/coupons", response_model=List[schemas.CouponResponse])
def list_coupons(db: Session = Depends(get_db)):
    return db.query(models.Coupon).all()
