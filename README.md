# linkstash 🔗

A personal link vault built with FastAPI and Postgres. Save URLs, attach tags, search and paginate — all through a REST API with JWT auth.

## What's here

- `app/main.py` — FastAPI app + `/health` endpoint
- `app/config.py` — settings loaded from environment variables
- `app/models.py` — SQLAlchemy ORM: `User`, `Link`, `Tag`
- `app/schemas.py` — Pydantic request/response models
- `app/auth.py` — bcrypt password hashing + JWT sign/verify
- `app/routers/users.py` — `POST /auth/signup`, `POST /auth/login`
- `app/routers/links.py` — full CRUD on links (JWT-protected)
- `app/routers/tags.py` — tag management
- `alembic/` — database migrations
- `Dockerfile` + `docker-compose.yml` — local dev stack

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

API is at `http://localhost:8000`, Swagger UI at `http://localhost:8000/docs`.

To apply migrations manually:

```bash
alembic upgrade head
```

## Stack

- Python 3.12
- FastAPI 0.111
- SQLAlchemy 2 + Alembic
- Postgres 16
- passlib (bcrypt) + python-jose (JWT)
