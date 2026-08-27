from pydantic import BaseModel, EmailStr
from typing import List, Optional
import datetime

# User Schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: Optional[str] = "Customer"

class UserCreate(UserBase):
    password: str
    referral_code: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    user_name: str

class UserResponse(UserBase):
    id: int
    loyalty_points: int
    referral_code: Optional[str]
    is_verified: bool
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# Destination Schemas
class DestinationBase(BaseModel):
    name: str
    country: str
    state: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    weather_info: Optional[str] = None
    things_to_do: Optional[str] = None
    nearby_attractions: Optional[str] = None
    travel_tips: Optional[str] = None

class DestinationResponse(DestinationBase):
    id: int

    class Config:
        from_attributes = True

# Package Schemas
class PackageBase(BaseModel):
    title: str
    description: Optional[str] = None
    price: float
    discount_price: Optional[float] = None
    duration_days: int
    category: str
    locations_covered: Optional[str] = None
    available_seats: Optional[int] = 20
    max_seats: Optional[int] = 20
    rating: Optional[float] = 5.0
    image_url: Optional[str] = None
    is_active: Optional[bool] = True

class PackageResponse(PackageBase):
    id: int

    class Config:
        from_attributes = True

# Booking Schemas
class BookingCreate(BaseModel):
    package_id: int
    travel_date: str
    travelers_count: int
    adults: int
    children: int
    rooms: int
    meal_plan: str
    pickup_point: Optional[str] = None
    special_requests: Optional[str] = None
    coupon_applied: Optional[str] = None

class BookingResponse(BaseModel):
    id: int
    user_id: int
    package_id: int
    booking_date: datetime.datetime
    travel_date: str
    travelers_count: int
    adults: int
    children: int
    rooms: int
    meal_plan: str
    pickup_point: Optional[str]
    special_requests: Optional[str]
    total_price: float
    coupon_applied: Optional[str]
    status: str
    invoice_no: str
    package: Optional[PackageResponse] = None

    class Config:
        from_attributes = True

# Payment Schemas
class PaymentCreate(BaseModel):
    booking_id: int
    transaction_id: str
    amount: float

class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    transaction_id: str
    amount: float
    payment_status: str
    payment_date: datetime.datetime

    class Config:
        from_attributes = True

# Review Schemas
class ReviewCreate(BaseModel):
    package_id: int
    rating: int
    comment: str

class ReviewResponse(BaseModel):
    id: int
    user_id: int
    package_id: int
    rating: int
    comment: str
    created_at: datetime.datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True

# Blog Schemas
class BlogBase(BaseModel):
    title: str
    content: str
    category: str
    image_url: Optional[str] = None

class BlogResponse(BlogBase):
    id: int
    author_name: str
    likes: int
    comments_count: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# Coupon Schemas
class CouponBase(BaseModel):
    code: str
    discount_percentage: float
    max_discount: float
    is_active: bool

class CouponResponse(CouponBase):
    id: int

    class Config:
        from_attributes = True

# Support Ticket Schemas
class SupportTicketCreate(BaseModel):
    subject: str
    message: str

class SupportTicketResponse(BaseModel):
    id: int
    user_id: int
    subject: str
    message: str
    status: str
    response: Optional[str] = None
    created_at: datetime.datetime

    class Config:
        from_attributes = True
