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
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            company TEXT NOT NULL,
            country TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
            product TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL
                CHECK (status IN ('Pending', 'Processing', 'Delivered', 'Cancelled'))
        );

        INSERT INTO customers VALUES (1025, 'ABC Technologies GmbH', 'Germany', 'Active');
        INSERT INTO orders VALUES (5001, 1025, 'Laptop', 2500, 'Pending');
        INSERT INTO orders VALUES (5002, 1025, 'Monitor', 800, 'Delivered');
        INSERT INTO orders VALUES (5003, 1025, 'Server', 7500, 'Cancelled');
    """)
    conn.commit()
    conn.close()

    monkeypatch.setattr(backend.database, "DB_PATH", db_path)
    with TestClient(app) as test_client:
        yield test_client


def test_pending_to_processing_is_allowed(client):
    response = client.patch("/orders/5001/status", json={"status": "Processing"})

    assert response.status_code == 200
    assert response.json()["status"] == "Processing"


def test_delivered_to_pending_is_rejected(client):
    response = client.patch("/orders/5002/status", json={"status": "Pending"})

    assert response.status_code == 409
    assert "Delivered" in response.json()["detail"]
    assert "Pending" in response.json()["detail"]


def test_cancelled_is_terminal(client):
    response = client.patch("/orders/5003/status", json={"status": "Processing"})

    assert response.status_code == 409
    assert "terminal" in response.json()["detail"].lower()


def test_missing_order_still_returns_404(client):
    response = client.patch("/orders/9999/status", json={"status": "Processing"})

    assert response.status_code == 404


def test_customer_status_update_accepts_case_insensitive_status(client):
    response = client.patch(
        "/customers/1025/status", json={"status": "inactive"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Inactive"


def test_customer_status_update_rejects_invalid_status(client):
    response = client.patch(
        "/customers/1025/status", json={"status": "Pending"}
    )

    assert response.status_code == 422


def test_customer_status_update_missing_customer_returns_404(client):
    response = client.patch(
        "/customers/9999/status", json={"status": "Inactive"}
    )

    assert response.status_code == 404
