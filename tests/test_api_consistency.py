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
        DROP TABLE IF EXISTS invoices;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            company TEXT NOT NULL,
            country TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE products (
            name TEXT PRIMARY KEY,
            stock INTEGER NOT NULL,
            price REAL NOT NULL
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
            product TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE invoices (
            invoice_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_status TEXT NOT NULL
        );

        INSERT INTO customers VALUES (1025, 'ABC Technologies GmbH', 'Germany', 'Active');
        INSERT INTO customers VALUES (1026, 'Percent % Company', 'USA', 'Active');
        INSERT INTO orders VALUES (5001, 1025, 'Laptop', 2500, 'Pending');
        INSERT INTO orders VALUES (5002, 1026, 'Monitor', 800, 'Delivered');
        INSERT INTO products VALUES ('Laptop', 15, 1250);
        INSERT INTO products VALUES ('50% Monitor', 30, 400);
    """)
    conn.commit()
    conn.close()

    monkeypatch.setattr(backend.database, "DB_PATH", db_path)
    with TestClient(app) as test_client:
        yield test_client


def test_company_percent_is_literal(client):
    response = client.get("/orders", params={"company": "%"})

    assert response.status_code == 200
    assert [row["order_id"] for row in response.json()] == [5002]


def test_product_percent_is_literal(client):
    response = client.get("/products", params={"name": "%"})

    assert response.status_code == 200
    assert [row["name"] for row in response.json()] == ["50% Monitor"]


def test_http_error_shape_is_consistent(client):
    response = client.get("/orders", params={"status": "Unknown"})

    assert response.status_code == 400
    assert "detail" in response.json()
    assert "errors" in response.json()


def test_validation_error_shape_is_consistent(client):
    response = client.patch("/orders/5001/status", json={"status": "unknown"})

    assert response.status_code == 422
    payload = response.json()
    assert payload["detail"] == "Request validation failed"
    assert payload["errors"]
