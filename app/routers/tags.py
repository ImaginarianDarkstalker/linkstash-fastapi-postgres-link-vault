"""Tag CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.schemas import TagCreate, TagOut

router = APIRouter(prefix="/tags", tags=["tags"])


@router.post("/", response_model=TagOut, status_code=201)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)) -> models.Tag:
    """Create a new tag.

    Returns 409 if a tag with that name already exists.
    Auth: not required — tags are global.
    """
    existing = db.query(models.Tag).filter(models.Tag.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="tag already exists")
    tag = models.Tag(name=payload.name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


@router.get("/", response_model=list[TagOut])
def list_tags(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)) -> list[models.Tag]:
    """Return all tags, ordered by name, with offset pagination."""
    return db.query(models.Tag).order_by(models.Tag.name).offset(skip).limit(limit).all()


@router.delete("/{tag_id}", status_code=204)
def delete_tag(tag_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a tag by ID. Removes it from all associated links via cascade."""
    tag = db.get(models.Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="tag not found")
    db.delete(tag)
    db.commit()
