import sqlite3

import pytest
from fastapi.testclient import TestClient

import backend.database
from backend.api_server import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "enterprise.db"
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            company TEXT NOT NULL,
            country TEXT NOT NULL
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
            product TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL
        );

        INSERT INTO customers VALUES (1026, 'Global Solutions Ltd', 'UK');
        INSERT INTO orders VALUES (5002, 1026, 'Monitor', 800, 'Delivered');
    """)
    conn.commit()
    conn.close()

    monkeypatch.setattr(backend.database, "DB_PATH", db_path)
    with TestClient(app) as test_client:
        yield test_client


def test_order_amount_can_be_updated(client):
    response = client.patch("/orders/5002/amount", json={"amount": 1200})

    assert response.status_code == 200
    assert response.json()["amount"] == 1200
    assert response.json()["status"] == "Delivered"


@pytest.mark.parametrize("amount", [0, -1])
def test_order_amount_must_be_positive(client, amount):
    response = client.patch("/orders/5002/amount", json={"amount": amount})

    assert response.status_code == 422


def test_order_amount_cannot_be_set_to_its_current_value(client):
    response = client.patch("/orders/5002/amount", json={"amount": 800})

    assert response.status_code == 409
    assert "already has amount" in response.json()["detail"]


def test_missing_order_amount_update_returns_404(client):
    response = client.patch("/orders/9999/amount", json={"amount": 1200})

    assert response.status_code == 404