import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import engine, Base, SessionLocal
from app.models import models
from app.auth import auth_handler
from app.routes import auth, packages, bookings, destinations, reviews, blogs, dashboard

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Luxury Travels API",
    description="Enterprise Tours & Travels Management Portal Backend",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router)
app.include_router(packages.router)
app.include_router(bookings.router)
app.include_router(destinations.router)
app.include_router(reviews.router)
app.include_router(blogs.router)
app.include_router(dashboard.router)

# Seed database with sample records if empty
@app.on_event("startup")
def seed_db():
    db = SessionLocal()
    try:
        # Check if users already seeded
        if db.query(models.User).count() == 0:
            # Create a default admin user
            admin_user = models.User(
                name="Travel Admin",
                email="admin@luxurytravels.com",
                hashed_password=auth_handler.get_password_hash("admin123"),
                role="Admin",
                is_verified=True,
                referral_code="ADMINREF",
                loyalty_points=500
            )
            # Create a default travel agent
            agent_user = models.User(
                name="Elena Agent",
                email="agent@luxurytravels.com",
                hashed_password=auth_handler.get_password_hash("agent123"),
                role="Agent",
                is_verified=True,
                referral_code="AGENTREF",
                loyalty_points=300
            )
            # Create a default customer
            customer_user = models.User(
                name="John Doe",
                email="john@example.com",
                hashed_password=auth_handler.get_password_hash("john123"),
                role="Customer",
                is_verified=True,
                referral_code="JOHNDOE1",
                loyalty_points=100
            )
            db.add_all([admin_user, agent_user, customer_user])
            db.commit()

        # Seed Destinations
        if db.query(models.Destination).count() == 0:
            d1 = models.Destination(
                name="Maldives",
                country="Maldives",
                state="Kaafu",
                description="Tropical paradise with crystal blue lagoons, overwater villas, and vibrant coral reefs.",
                image_url="https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=800&q=85",
                weather_info="Sunny, 29 C",
                things_to_do="Snorkeling, Scuba Diving, Sunset Cruise, Spa Treatments",
                nearby_attractions="Male City, Maafushi Island, Banana Reef",
                travel_tips="Pack light clothing, carry reef-safe sunscreen, and respect local customs."
            )
            d2 = models.Destination(
                name="Santorini",
                country="Greece",
                state="Cyclades",
                description="Clifftop whitewashed villages, stunning caldera sunsets, and blue-domed churches.",
                image_url="https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=800&q=85",
                weather_info="Sunny, 24 C",
                things_to_do="Caldera Hiking, Wine Tasting, Sunset Yachting",
                nearby_attractions="Oia Village, Red Beach, Akrotiri Archaeological Site",
                travel_tips="Book sunset restaurants in advance; wear comfortable walking shoes for cobblestones."
            )
            d3 = models.Destination(
                name="Swiss Alps",
                country="Switzerland",
                state="Valais",
                description="Snow-capped peaks, scenic mountain train journeys, and world-class ski slopes.",
                image_url="https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=800&q=85",
                weather_info="Snowy, 2 C",
                things_to_do="Skiing, Snowboarding, Scenic Train Rides, Cheese Fondue Tasting",
                nearby_attractions="Matterhorn, Zermatt Village, Jungfraujoch",
                travel_tips="Get a Swiss Travel Pass for seamless train travel; dress in warm layers."
            )
            db.add_all([d1, d2, d3])
            db.commit()

        # Seed Packages
        if db.query(models.Package).count() == 0:
            p1 = models.Package(
                title="Ultra Luxury Maldives Getaway",
                description="Indulge in a 5-night ultra luxury stay in a private overwater villa with infinity pool, all-inclusive gourmet meals, spa session, and private speedboat transfers.",
                price=2500.0,
                discount_price=2200.0,
                duration_days=5,
                category="Luxury",
                locations_covered="Male, Kaafu Atoll, Baros Island",
                available_seats=12,
                max_seats=15,
                rating=4.9,
                image_url="https://images.unsplash.com/photo-1439066615861-d1af74d74000?auto=format&fit=crop&w=800&q=85",
                is_active=True
            )
            p2 = models.Package(
                title="Romantic Santorini Sunset Cruise & Tour",
                description="Experience the magic of Greece with 4 nights in Oia clifftop suites, guided wine tasting, private sunset catamaran cruise, and historical walking tours.",
                price=1800.0,
                discount_price=1650.0,
                duration_days=4,
                category="Honeymoon",
                locations_covered="Athens, Santorini, Oia",
                available_seats=8,
                max_seats=10,
                rating=4.8,
                image_url="https://images.unsplash.com/photo-1533105079780-92b9be482077?auto=format&fit=crop&w=800&q=85",
                is_active=True
            )
            p3 = models.Package(
                title="Adventure Swiss Alps Explorer",
                description="Gear up for an adrenaline-filled 7 days of paragliding, guided hiking, glacier walking, and scenic alpine train rides through the heart of Switzerland.",
                price=3200.0,
                discount_price=3000.0,
                duration_days=7,
                category="Adventure",
                locations_covered="Zurich, Zermatt, Interlaken",
                available_seats=10,
                max_seats=12,
                rating=4.7,
                image_url="https://images.unsplash.com/photo-1502784444187-359ac186c5bb?auto=format&fit=crop&w=800&q=85",
                is_active=True
            )
            db.add_all([p1, p2, p3])
            db.commit()

        # Seed Coupons
        if db.query(models.Coupon).count() == 0:
            c1 = models.Coupon(code="WELCOME10", discount_percentage=10.0, max_discount=200.0, is_active=True)
            c2 = models.Coupon(code="LUXTRAVEL", discount_percentage=15.0, max_discount=500.0, is_active=True)
            db.add_all([c1, c2])
            db.commit()

        # Seed Blogs
        if db.query(models.Blog).count() == 0:
            b1 = models.Blog(
                title="10 Tips for Packing Light on Luxury Trips",
                content="Packing light doesn't mean sacrificing style. Focus on versatile high-quality fabrics, solid color combinations, and functional travel accessories. Select footwear that transitions easily from day tours to fine dining.",
                category="Travel Tips",
                author_name="Elena Agent",
                image_url="https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=800&q=85",
                likes=42,
                comments_count=5
            )
            b2 = models.Blog(
                title="Exploring Switzerland on a Scenic Train Adventure",
                content="The Swiss travel system is legendary. Route your trip via the Bernina Express or the Glacier Express to experience unparalleled alpine vistas, deep gorges, and crystal-clear mountain streams in comfort.",
                category="Luxury Travel",
                author_name="Travel Admin",
                image_url="https://images.unsplash.com/photo-1531366936337-7c912a4589a7?auto=format&fit=crop&w=800&q=85",
                likes=58,
                comments_count=12
            )
            db.add_all([b1, b2])
            db.commit()

    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Welcome to the Luxury Tours & Travels Management Portal API!"}
