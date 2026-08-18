"""Link CRUD endpoints (JWT-protected)."""

from fastapi import APIRouter, Depends, HTTPException, Security
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app import auth, models
from app.database import get_db
from app.schemas import LinkCreate, LinkOut, LinkUpdate

router = APIRouter(prefix="/links", tags=["links"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def _current_user(
    token: str = Security(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    """FastAPI dependency — resolve the JWT to a User row.

    Raises 401 if the token is invalid or the user no longer exists.
    """
    try:
        user_id = auth.get_current_user_id(token, db)
    except JWTError:
        raise HTTPException(status_code=401, detail="invalid or expired token")
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="user not found")
    return user


@router.get("/", response_model=list[LinkOut])
def list_links(
    skip: int = 0,
    limit: int = 20,
    tag: str | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(_current_user),
) -> list[models.Link]:
    """Return the authenticated user's links, newest first.

    Optional *tag* filter narrows to links carrying that tag name.
    Pagination via *skip* / *limit*.
    """
    q = (
        db.query(models.Link)
        .filter(models.Link.owner_id == current_user.id)
        .order_by(models.Link.created_at.desc())
    )
    if tag:
        q = q.join(models.Link.tags).filter(models.Tag.name == tag)
    return q.offset(skip).limit(limit).all()


@router.post("/", response_model=LinkOut, status_code=201)
def create_link(
    payload: LinkCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(_current_user),
) -> models.Link:
    """Save a new link owned by the current user.

    *tag_ids* must reference existing tags; 404 if any are missing.
    """
    tags = _resolve_tags(payload.tag_ids, db)
    link = models.Link(
        url=str(payload.url),
        title=payload.title,
        description=payload.description,
        owner_id=current_user.id,
        tags=tags,
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


@router.get("/{link_id}", response_model=LinkOut)
def get_link(
    link_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(_current_user),
) -> models.Link:
    """Return a single link by ID. 404 if not found or not owned by caller."""
    link = _own_link_or_404(link_id, current_user.id, db)
    return link


@router.patch("/{link_id}", response_model=LinkOut)
def update_link(
    link_id: int,
    payload: LinkUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(_current_user),
) -> models.Link:
    """Partially update a link. Only supplied fields are changed."""
    link = _own_link_or_404(link_id, current_user.id, db)
    if payload.url is not None:
        link.url = str(payload.url)
    if payload.title is not None:
        link.title = payload.title
    if payload.description is not None:
        link.description = payload.description
    if payload.tag_ids is not None:
        link.tags = _resolve_tags(payload.tag_ids, db)
    db.commit()
    db.refresh(link)
    return link


@router.delete("/{link_id}", status_code=204)
def delete_link(
    link_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(_current_user),
) -> None:
    """Delete a link. 404 if not found or not owned by caller."""
    link = _own_link_or_404(link_id, current_user.id, db)
    db.delete(link)
    db.commit()


# ── helpers ───────────────────────────────────────────────────────────────────

def _own_link_or_404(link_id: int, user_id: int, db: Session) -> models.Link:
    """Fetch a link that belongs to *user_id*, or raise 404."""
    link = db.get(models.Link, link_id)
    if not link or link.owner_id != user_id:
        raise HTTPException(status_code=404, detail="link not found")
    return link


def _resolve_tags(tag_ids: list[int], db: Session) -> list[models.Tag]:
    """Resolve a list of tag IDs to Tag rows. Raises 404 on any missing ID."""
    tags = db.query(models.Tag).filter(models.Tag.id.in_(tag_ids)).all()
    found_ids = {t.id for t in tags}
    missing = set(tag_ids) - found_ids
    if missing:
        raise HTTPException(status_code=404, detail=f"tags not found: {sorted(missing)}")
    return tags
