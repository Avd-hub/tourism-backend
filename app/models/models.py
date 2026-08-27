import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Table
from sqlalchemy.orm import relationship
from app.database.connection import Base

# Association Table for Wishlist
wishlist_table = Table(
    'wishlist',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('package_id', Integer, ForeignKey('packages.id', ondelete='CASCADE'), primary_key=True)
)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Customer") # "Customer", "Agent", "Admin"
    loyalty_points = Column(Integer, default=0)
    referral_code = Column(String, unique=True, nullable=True)
    referred_by = Column(String, nullable=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    bookings = relationship("Booking", back_populates="user")
    reviews = relationship("Review", back_populates="user")
    support_tickets = relationship("SupportTicket", back_populates="user")
    wishlist = relationship("Package", secondary=wishlist_table, back_populates="wished_by")

class Destination(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    country = Column(String, nullable=False)
    state = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    image_url = Column(String, nullable=True)
    weather_info = Column(String, nullable=True) # JSON or descriptive string
    things_to_do = Column(Text, nullable=True) # Comma-separated or JSON
    nearby_attractions = Column(Text, nullable=True)
    travel_tips = Column(Text, nullable=True)

class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    discount_price = Column(Float, nullable=True)
    duration_days = Column(Integer, nullable=False)
    category = Column(String, nullable=False) # e.g. "Luxury", "Adventure", "Honeymoon", "Pilgrimage", "Wildlife", "Cruise"
    locations_covered = Column(String, nullable=True) # Comma-separated locations
    available_seats = Column(Integer, default=20)
    max_seats = Column(Integer, default=20)
    rating = Column(Float, default=5.0)
    image_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

    bookings = relationship("Booking", back_populates="package")
    reviews = relationship("Review", back_populates="package")
    wished_by = relationship("User", secondary=wishlist_table, back_populates="wishlist")

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    package_id = Column(Integer, ForeignKey("packages.id"))
    booking_date = Column(DateTime, default=datetime.datetime.utcnow)
    travel_date = Column(String, nullable=False)
    travelers_count = Column(Integer, nullable=False, default=1)
    adults = Column(Integer, default=1)
    children = Column(Integer, default=0)
    rooms = Column(Integer, default=1)
    meal_plan = Column(String, default="Standard") # "None", "Standard", "Half Board", "Full Board"
    pickup_point = Column(String, nullable=True)
    special_requests = Column(Text, nullable=True)
    total_price = Column(Float, nullable=False)
    coupon_applied = Column(String, nullable=True)
    status = Column(String, default="Upcoming") # "Upcoming", "Completed", "Cancelled"
    invoice_no = Column(String, unique=True, nullable=False)

    user = relationship("User", back_populates="bookings")
    package = relationship("Package", back_populates="bookings")
    payments = relationship("Payment", back_populates="booking")

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"))
    transaction_id = Column(String, unique=True, nullable=False)
    amount = Column(Float, nullable=False)
    payment_status = Column(String, default="Success") # "Success", "Pending", "Failed", "Refunded"
    payment_date = Column(DateTime, default=datetime.datetime.utcnow)

    booking = relationship("Booking", back_populates="payments")

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    package_id = Column(Integer, ForeignKey("packages.id"))
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="reviews")
    package = relationship("Package", back_populates="reviews")

class Blog(Base):
    __tablename__ = "blogs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String, default="Travel Tips")
    author_name = Column(String, default="Travel Admin")
    image_url = Column(String, nullable=True)
    likes = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, nullable=False, index=True)
    discount_percentage = Column(Float, default=10.0)
    max_discount = Column(Float, default=500.0)
    is_active = Column(Boolean, default=True)

class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    subject = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String, default="Open") # "Open", "Resolved", "Closed"
    response = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="support_tickets")

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String, nullable=False)
    details = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
