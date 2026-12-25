"""Karkas FastAPI Starter — SQLite CRUD, JWT Auth, request-ID middleware & Swagger UI."""

from __future__ import annotations

import os
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel

from security import create_access_token, decode_access_token, hash_password, verify_password

DB_PATH = os.getenv("DB_PATH", "api.db")


def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db() -> None:
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner TEXT NOT NULL,
                title TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


init_db()
app = FastAPI(title="Karkas FastAPI Starter", version="2.0.0")


@app.middleware("http")
async def request_timing(request: Request, call_next):
    rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"] = rid
    response.headers["X-Process-Time-Ms"] = f"{ms:.2f}"
    return response


def current_user(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    try:
        payload = decode_access_token(authorization.removeprefix("Bearer ").strip())
        return str(payload["sub"])
    except Exception as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


class AuthIn(BaseModel):
    email: str
    password: str


class ItemIn(BaseModel):
    title: str
    status: str = "active"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.post("/auth/register", status_code=201)
def register(body: AuthIn) -> dict[str, str]:
    with _conn() as c:
        try:
            c.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                (body.email.lower(), hash_password(body.password)),
            )
            c.commit()
        except sqlite3.IntegrityError as exc:
            raise HTTPException(status_code=409, detail="Email already registered") from exc
    return {"access_token": create_access_token(body.email.lower()), "token_type": "bearer"}


@app.post("/auth/login")
def login(body: AuthIn) -> dict[str, str]:
    with _conn() as c:
        row = c.execute("SELECT * FROM users WHERE email = ?", (body.email.lower(),)).fetchone()
    if not row or not verify_password(body.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": create_access_token(row["email"]), "token_type": "bearer"}


@app.get("/items")
def list_items(user: str = Depends(current_user)) -> list[dict[str, Any]]:
    with _conn() as c:
        rows = c.execute("SELECT * FROM items WHERE owner = ? ORDER BY id DESC", (user,)).fetchall()
    return [dict(r) for r in rows]


@app.post("/items", status_code=201)
def create_item(payload: ItemIn, user: str = Depends(current_user)) -> dict[str, Any]:
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO items (owner, title, status) VALUES (?, ?, ?)",
            (user, payload.title, payload.status),
        )
        c.commit()
        row = c.execute("SELECT * FROM items WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


@app.delete("/items/{item_id}")
def delete_item(item_id: int, user: str = Depends(current_user)) -> dict[str, bool]:
    with _conn() as c:
        cur = c.execute("DELETE FROM items WHERE id = ? AND owner = ?", (item_id, user))
        c.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"deleted": True}
