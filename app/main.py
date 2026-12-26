import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB_URL = os.getenv("DATABASE_URL", "postgresql://app:app@localhost:5432/app")
VERSION = os.getenv("APP_VERSION", "v1")


def query(sql, params=()):
    with psycopg.connect(DB_URL, connect_timeout=3) as conn:
        cur = conn.execute(sql, params)
        return cur.fetchall() if cur.description else []


@asynccontextmanager
async def lifespan(app):
    query("CREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT NOT NULL)")
    yield


app = FastAPI(lifespan=lifespan)


class Item(BaseModel):
    name: str


@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION}


@app.get("/ready")
def ready():
    try:
        query("SELECT 1")
    except psycopg.Error:
        raise HTTPException(503, "database unavailable")
    return {"status": "ready"}


@app.get("/items")
def list_items():
    raise HTTPException(500, "deliberate canary test")
    return [{"id": i, "name": n} for i, n in query("SELECT id, name FROM items ORDER BY id")]


@app.post("/items", status_code=201)
def add_item(item: Item):
    [(new_id,)] = query("INSERT INTO items (name) VALUES (%s) RETURNING id", (item.name,))
    return {"id": new_id, "name": item.name}
