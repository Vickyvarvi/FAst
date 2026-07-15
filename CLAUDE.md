# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Early-stage FastAPI + SQLAlchemy user-management service backed by PostgreSQL. The project is scaffolding only — there is no application entry point, no API routes, and no `main.py` yet. The `app/` package currently defines the DB engine, the `User` ORM model, Pydantic schemas, and one service function.

## Commands

Everything runs inside the checked-in virtualenv at `.venv` (Python 3.13).

```bash
source .venv/bin/activate          # activate the venv
pip install -r requirements.txt    # install declared deps

# Run the API (once an ASGI app exists, e.g. app/main.py with `app` instance):
uvicorn app.main:app --reload
```

There are no tests, linter config, or build step in this repo.

## Architecture

- `app/configuration.py` — loads `DATABASE_URL` from `.env` via `python-dotenv`.
- `app/database.py` — SQLAlchemy `engine`, `SessionLocal`, `Base`, and the `get_db()` FastAPI dependency (yields a session, closes on teardown).
- `app/models.py` — `User` ORM model (`users` table): `id, name, email, password, is_active, created_at`.
- `app/schemas.py` — Pydantic request/response models: `UserCreate`, `UserResponse`, `UserUpdate`.
- `app/service.py` — `add_users(user, db)` persists a `User` and returns it.

Imports use the `app.` package prefix (e.g. `from app.database import Base`), so run commands from the repo root, not from inside `app/`.

## Known gaps and inconsistencies

These are unfinished/broken and likely need fixing before the app runs — do not assume they are intentional:

- **No ASGI entry point.** Nothing instantiates `FastAPI()` or wires routes; `get_db` and `add_users` are unused.
- **Field-name mismatch in `service.py`.** It constructs `User(Username=user.username, ...)`, but the model column is `name` (not `Username`) and the schema field is `username`. This will raise on execution.
- **Missing runtime deps in `requirements.txt`.** The code needs a PostgreSQL driver (e.g. `psycopg2-binary`), `python-dotenv`, and `pydantic[email]` (for `EmailStr`) — none are listed, and the driver + email-validator are not installed in `.venv`. `requirements.txt` only lists `fastapi`, `uvicorn[standard]`, `sqlalchemy`.
- **No table creation / migrations.** `Base.metadata.create_all(engine)` is never called and there is no Alembic setup.
- **`schemas.py` uses `username` while `models.py` uses `name`** — pick one convention when adding CRUD.

## Configuration

`DATABASE_URL` is required and read from `.env` at the repo root (points at a local Postgres `FAst` database). The app will fail at import time (`create_engine(None)`) if it is unset.
