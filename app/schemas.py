"""Pydantic schemas for request validation and response serialization."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, HttpUrl


# ── User ──────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    """Payload for POST /auth/signup."""

    email: EmailStr
    password: str


class UserOut(BaseModel):
    """User fields returned in API responses (no password)."""

    id: int
    email: EmailStr
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """JWT access token returned after login or signup."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Claims extracted from a validated JWT."""

    user_id: int | None = None


# ── Tag ───────────────────────────────────────────────────────────────────────

class TagCreate(BaseModel):
    """Payload for POST /tags."""

    name: str


class TagOut(BaseModel):
    """Tag fields returned in API responses."""

    id: int
    name: str

    model_config = {"from_attributes": True}


# ── Link ──────────────────────────────────────────────────────────────────────

class LinkCreate(BaseModel):
    """Payload for POST /links."""

    url: HttpUrl
    title: str | None = None
    description: str | None = None
    tag_ids: list[int] = []


class LinkUpdate(BaseModel):
    """Payload for PATCH /links/{id}. All fields optional."""

    url: HttpUrl | None = None
    title: str | None = None
    description: str | None = None
    tag_ids: list[int] | None = None


class LinkOut(BaseModel):
    """Link fields returned in API responses."""

    id: int
    url: str
    title: str | None
    description: str | None
    created_at: datetime
    updated_at: datetime
    tags: list[TagOut] = []

    model_config = {"from_attributes": True}


class Page(BaseModel):
    """Generic pagination envelope."""

    total: int
    page: int
    page_size: int
    items: list
