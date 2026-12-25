import psycopg
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_ready_fails_without_db(monkeypatch):
    def broken(*args):
        raise psycopg.OperationalError()

    monkeypatch.setattr(main, "query", broken)
    assert client.get("/ready").status_code == 503
