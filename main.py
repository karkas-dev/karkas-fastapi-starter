"""Karkas FastAPI Starter — clean REST API template with health check & CRUD."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Karkas FastAPI Starter", version="1.0.0")

ITEMS: dict[int, dict[str, Any]] = {}
_next_id = 1


class ItemIn(BaseModel):
    title: str
    status: str = "active"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.get("/items")
def list_items() -> list[dict[str, Any]]:
    return list(ITEMS.values())


@app.post("/items", status_code=201)
def create_item(payload: ItemIn) -> dict[str, Any]:
    global _next_id
    item = {"id": _next_id, **payload.model_dump()}
    ITEMS[_next_id] = item
    _next_id += 1
    return item


@app.get("/items/{item_id}")
def get_item(item_id: int) -> dict[str, Any]:
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    return ITEMS[item_id]


@app.delete("/items/{item_id}")
def delete_item(item_id: int) -> dict[str, bool]:
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    del ITEMS[item_id]
    return {"deleted": True}
