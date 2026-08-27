import random
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.connection import get_db
from app.models import models
from app.schemas import schemas
from app.auth import auth_handler

router = APIRouter(prefix="/api/destinations", tags=["Destinations"])

@router.get("", response_model=List[schemas.DestinationResponse])
def get_destinations(db: Session = Depends(get_db)):
    return db.query(models.Destination).all()

@router.get("/{dest_id}", response_model=schemas.DestinationResponse)
def get_destination(dest_id: int, db: Session = Depends(get_db)):
    dest = db.query(models.Destination).filter(models.Destination.id == dest_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    return dest

@router.post("", response_model=schemas.DestinationResponse)
def create_destination(
    dest: schemas.DestinationBase,
    admin: models.User = Depends(auth_handler.get_current_admin),
    db: Session = Depends(get_db)
):
    new_dest = models.Destination(**dest.model_dump())
    db.add(new_dest)
    db.commit()
    db.refresh(new_dest)
    return new_dest

@router.get("/{dest_id}/weather")
def get_destination_weather(dest_id: int, db: Session = Depends(get_db)):
    dest = db.query(models.Destination).filter(models.Destination.id == dest_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    
    # Simulate weather widget data
    temp = random.randint(18, 32)
    conditions = random.choice(["Sunny", "Cloudy", "Rainy", "Partly Cloudy", "Breezy"])
    humidity = random.randint(40, 80)
    wind_speed = random.randint(5, 25)
    
    return {
        "destination": dest.name,
        "temperature_c": temp,
        "condition": conditions,
        "humidity_percentage": humidity,
        "wind_speed_kph": wind_speed
    }
