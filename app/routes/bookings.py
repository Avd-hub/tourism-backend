import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.connection import get_db
from app.models import models
from app.schemas import schemas
from app.auth import auth_handler

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

@router.post("", response_model=schemas.BookingResponse)
def create_booking(
    booking_data: schemas.BookingCreate,
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    pkg = db.query(models.Package).filter(models.Package.id == booking_data.package_id).first()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")
        
    if pkg.available_seats < booking_data.travelers_count:
        raise HTTPException(status_code=400, detail="Not enough seats available")

    # Base price calculation
    base_price = (pkg.discount_price if pkg.discount_price else pkg.price) * booking_data.travelers_count
    
    # Meal plan extra costs
    meal_costs = {
        "Standard": 20.0,
        "Half Board": 50.0,
        "Full Board": 90.0,
        "None": 0.0
    }
    meal_rate = meal_costs.get(booking_data.meal_plan, 0.0)
    base_price += meal_rate * booking_data.travelers_count

    # Apply Coupon if provided
    discount = 0.0
    if booking_data.coupon_applied:
        coupon = db.query(models.Coupon).filter(
            models.Coupon.code == booking_data.coupon_applied,
            models.Coupon.is_active == True
        ).first()
        if coupon:
            discount = (coupon.discount_percentage / 100.0) * base_price
            if discount > coupon.max_discount:
                discount = coupon.max_discount
        else:
            raise HTTPException(status_code=400, detail="Invalid or inactive coupon code")

    subtotal = base_price - discount
    gst = subtotal * 0.18  # 18% GST
    final_total = subtotal + gst

    invoice_no = f"INV-{uuid.uuid4().hex[:8].upper()}"

    # Deduct seats
    pkg.available_seats -= booking_data.travelers_count

    # Award loyalty points for booking (10% of total price in points)
    current_user.loyalty_points += int(final_total * 0.1)

    new_booking = models.Booking(
        user_id=current_user.id,
        package_id=booking_data.package_id,
        travel_date=booking_data.travel_date,
        travelers_count=booking_data.travelers_count,
        adults=booking_data.adults,
        children=booking_data.children,
        rooms=booking_data.rooms,
        meal_plan=booking_data.meal_plan,
        pickup_point=booking_data.pickup_point,
        special_requests=booking_data.special_requests,
        total_price=final_total,
        coupon_applied=booking_data.coupon_applied,
        status="Upcoming",
        invoice_no=invoice_no
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    # Automatically create a payment record
    new_payment = models.Payment(
        booking_id=new_booking.id,
        transaction_id=f"TXN-{uuid.uuid4().hex[:12].upper()}",
        amount=final_total,
        payment_status="Success"
    )
    db.add(new_payment)
    db.commit()

    return new_booking

@router.get("", response_model=List[schemas.BookingResponse])
def get_user_bookings(
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Booking).filter(models.Booking.user_id == current_user.id).all()

@router.get("/{booking_id}", response_model=schemas.BookingResponse)
def get_booking_details(
    booking_id: int,
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    booking = db.query(models.Booking).filter(
        models.Booking.id == booking_id,
        models.Booking.user_id == current_user.id
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking

@router.post("/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    booking = db.query(models.Booking).filter(
        models.Booking.id == booking_id,
        models.Booking.user_id == current_user.id
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if booking.status == "Cancelled":
        raise HTTPException(status_code=400, detail="Booking already cancelled")
        
    booking.status = "Cancelled"
    
    # Return seats to package
    pkg = db.query(models.Package).filter(models.Package.id == booking.package_id).first()
    if pkg:
        pkg.available_seats += booking.travelers_count
        
    # Set payment status to Refunded
    payment = db.query(models.Payment).filter(models.Payment.booking_id == booking.id).first()
    if payment:
        payment.payment_status = "Refunded"
        
    db.commit()
    return {"message": "Booking cancelled successfully and refund initiated"}
