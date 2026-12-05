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
            company TEXT NOT NULL
        );

        CREATE TABLE invoices (
            invoice_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
            amount REAL NOT NULL,
            payment_status TEXT NOT NULL
        );

        INSERT INTO customers VALUES (1027, 'TechVision GmbH');
        INSERT INTO customers VALUES (1029, 'NextWave Ltd');
        INSERT INTO invoices VALUES (7003, 1027, 7500, 'Unpaid');
    """)
    conn.commit()
    conn.close()

    monkeypatch.setattr(backend.database, "DB_PATH", db_path)
    with TestClient(app) as test_client:
        yield test_client


def test_invoice_can_be_reassigned_to_an_existing_customer(client):
    response = client.patch(
        "/invoices/7003/customer", json={"customer_id": 1029}
    )

    assert response.status_code == 200
    assert response.json()["customer_id"] == 1029
    assert response.json()["company"] == "NextWave Ltd"


def test_invoice_cannot_be_assigned_to_a_missing_customer(client):
    response = client.patch(
        "/invoices/7003/customer", json={"customer_id": 9999}
    )

    assert response.status_code == 404
    assert "Customer 9999 not found" in response.json()["detail"]
    invoice = client.get("/invoices/7003").json()
    assert invoice["customer_id"] == 1027


def test_invoice_cannot_be_reassigned_to_its_current_customer(client):
    response = client.patch(
        "/invoices/7003/customer", json={"customer_id": 1027}
    )

    assert response.status_code == 409
    assert "already belongs" in response.json()["detail"]


def test_missing_invoice_returns_not_found(client):
    response = client.patch(
        "/invoices/9999/customer", json={"customer_id": 1029}
    )

    assert response.status_code == 404


def test_customer_id_must_be_positive(client):
    response = client.patch(
        "/invoices/7003/customer", json={"customer_id": 0}
    )

    assert response.status_code == 422