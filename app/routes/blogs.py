from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.connection import get_db
from app.models import models
from app.schemas import schemas
from app.auth import auth_handler

router = APIRouter(prefix="/api/blogs", tags=["Blogs"])

@router.get("", response_model=List[schemas.BlogResponse])
def get_blogs(category: Optional[str] = None, db: Session = Depends(get_db)):
    if category:
        return db.query(models.Blog).filter(models.Blog.category.ilike(category)).all()
    return db.query(models.Blog).all()

@router.get("/{blog_id}", response_model=schemas.BlogResponse)
def get_blog(blog_id: int, db: Session = Depends(get_db)):
    blog = db.query(models.Blog).filter(models.Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    return blog

@router.post("", response_model=schemas.BlogResponse)
def create_blog(
    blog_data: schemas.BlogBase,
    current_user: models.User = Depends(auth_handler.get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["Admin", "Agent"]:
        raise HTTPException(status_code=403, detail="Only Admins or Agents can publish blogs")
        
    new_blog = models.Blog(
        title=blog_data.title,
        content=blog_data.content,
        category=blog_data.category,
        image_url=blog_data.image_url,
        author_name=current_user.name
    )
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return new_blog

@router.post("/{blog_id}/like")
def like_blog(blog_id: int, db: Session = Depends(get_db)):
    blog = db.query(models.Blog).filter(models.Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    
    blog.likes += 1
    db.commit()
    return {"message": "Blog liked", "likes": blog.likes}
