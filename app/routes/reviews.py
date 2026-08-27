from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.connection import get_db
from app.models import models
from app.schemas import schemas
from app.auth import auth_handler

router = APIRouter(prefix="/api/reviews", tags=["Reviews"])

@router.get("/package/{package_id}", response_model=List[schemas.ReviewResponse])
def get_package_reviews(package_id: int, db: Session = Depends(get_db)):
    return db.query(models.Review).filter(models.Review.package_id == package_id).all()

@router.post("", response_model=schemas.ReviewResponse)
def create_review(
    review_data: schemas.ReviewCreate,
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    # Verify booking exists for this user and package
    booking = db.query(models.Booking).filter(
        models.Booking.user_id == current_user.id,
        models.Booking.package_id == review_data.package_id
    ).first()
    
    if not booking:
        raise HTTPException(
            status_code=400, 
            detail="You can only review packages you have booked"
        )
        
    new_review = models.Review(
        user_id=current_user.id,
        package_id=review_data.package_id,
        rating=review_data.rating,
        comment=review_data.comment
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    
    # Recalculate package average rating
    all_reviews = db.query(models.Review).filter(models.Review.package_id == review_data.package_id).all()
    if all_reviews:
        avg_rating = sum(r.rating for r in all_reviews) / len(all_reviews)
        pkg = db.query(models.Package).filter(models.Package.id == review_data.package_id).first()
        if pkg:
            pkg.rating = round(avg_rating, 1)
            db.commit()
            
    return new_review
