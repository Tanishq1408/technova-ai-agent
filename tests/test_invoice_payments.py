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
                CHECK (payment_status IN ('Paid', 'Unpaid'))
        );

        INSERT INTO customers VALUES (1025, 'ABC Technologies GmbH');
        INSERT INTO invoices VALUES (7001, 1025, 2500, 'Unpaid');
        INSERT INTO invoices VALUES (7002, 1025, 800, 'Paid');
    """)
    conn.commit()
    conn.close()

    monkeypatch.setattr(backend.database, "DB_PATH", db_path)
    with TestClient(app) as test_client:
        yield test_client


def test_unpaid_invoice_can_be_marked_paid(client):
    response = client.patch(
        "/invoices/7001/payment-status",
        json={"payment_status": "paid"},
    )

    assert response.status_code == 200
    assert response.json()["payment_status"] == "Paid"


def test_paid_invoice_cannot_be_reverted_to_unpaid(client):
    response = client.patch(
        "/invoices/7002/payment-status",
        json={"payment_status": "Unpaid"},
    )

    assert response.status_code == 409
    assert "cannot be changed back" in response.json()["detail"]


def test_invoice_already_paid_returns_conflict(client):
    response = client.patch(
        "/invoices/7002/payment-status",
        json={"payment_status": "Paid"},
    )

    assert response.status_code == 409
    assert "already has payment status" in response.json()["detail"]


def test_invalid_payment_status_is_rejected(client):
    response = client.patch(
        "/invoices/7001/payment-status",
        json={"payment_status": "Pending"},
    )

    assert response.status_code == 422


def test_missing_invoice_returns_not_found(client):
    response = client.patch(
        "/invoices/9999/payment-status",
        json={"payment_status": "Paid"},
    )

    assert response.status_code == 404