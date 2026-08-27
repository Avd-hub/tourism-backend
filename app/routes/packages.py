from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.connection import get_db
from app.models import models
from app.schemas import schemas
from app.auth import auth_handler

router = APIRouter(prefix="/api/packages", tags=["Packages"])

@router.get("", response_model=List[schemas.PackageResponse])
def get_packages(
    destination: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    duration: Optional[int] = Query(None),
    category: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("price"), # "price", "rating", "duration"
    order: Optional[str] = Query("asc"), # "asc", "desc"
    db: Session = Depends(get_db)
):
    query = db.query(models.Package).filter(models.Package.is_active == True)
    
    if destination:
        query = query.filter(models.Package.locations_covered.ilike(f"%{destination}%"))
    if min_price is not None:
        query = query.filter(models.Package.price >= min_price)
    if max_price is not None:
        query = query.filter(models.Package.price <= max_price)
    if duration is not None:
        query = query.filter(models.Package.duration_days == duration)
    if category:
        query = query.filter(models.Package.category.ilike(category))

    # Sorting
    if sort_by == "price":
        sort_attr = models.Package.price
    elif sort_by == "rating":
        sort_attr = models.Package.rating
    elif sort_by == "duration":
        sort_attr = models.Package.duration_days
    else:
        sort_attr = models.Package.price

    if order == "desc":
        query = query.order_by(sort_attr.desc())
    else:
        query = query.order_by(sort_attr.asc())

    return query.all()

@router.get("/{package_id}", response_model=schemas.PackageResponse)
def get_package(package_id: int, db: Session = Depends(get_db)):
    pkg = db.query(models.Package).filter(models.Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")
    return pkg

@router.post("", response_model=schemas.PackageResponse)
def create_package(
    pkg: schemas.PackageBase,
    admin: models.User = Depends(auth_handler.get_current_admin),
    db: Session = Depends(get_db)
):
    new_pkg = models.Package(**pkg.model_dump())
    db.add(new_pkg)
    db.commit()
    db.refresh(new_pkg)
    return new_pkg

@router.put("/{package_id}", response_model=schemas.PackageResponse)
def update_package(
    package_id: int,
    pkg_data: schemas.PackageBase,
    admin: models.User = Depends(auth_handler.get_current_admin),
    db: Session = Depends(get_db)
):
    pkg = db.query(models.Package).filter(models.Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")
    
    for key, val in pkg_data.model_dump().items():
        setattr(pkg, key, val)
        
    db.commit()
    db.refresh(pkg)
    return pkg

@router.delete("/{package_id}")
def delete_package(
    package_id: int,
    admin: models.User = Depends(auth_handler.get_current_admin),
    db: Session = Depends(get_db)
):
    pkg = db.query(models.Package).filter(models.Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")
    
    db.delete(pkg)
    db.commit()
    return {"message": "Package deleted successfully"}

# Wishlist toggle
@router.post("/{package_id}/wishlist")
def toggle_wishlist(
    package_id: int,
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    pkg = db.query(models.Package).filter(models.Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")
        
    if pkg in current_user.wishlist:
        current_user.wishlist.remove(pkg)
        action = "removed"
    else:
        current_user.wishlist.append(pkg)
        action = "added"
        
    db.commit()
    return {"message": f"Package {action} from wishlist", "wishlist_status": action == "added"}

@router.get("/user/wishlist", response_model=List[schemas.PackageResponse])
def get_user_wishlist(
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    return current_user.wishlist
