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
        CREATE TABLE products (
            name TEXT PRIMARY KEY,
            stock INTEGER NOT NULL CHECK (stock >= 0),
            price REAL NOT NULL
        );

        INSERT INTO products VALUES ('Server', 5, 7500);
    """)
    conn.commit()
    conn.close()

    monkeypatch.setattr(backend.database, "DB_PATH", db_path)
    with TestClient(app) as test_client:
        yield test_client


def test_product_stock_can_be_updated_without_changing_price(client):
    response = client.patch("/products/Server/stock", json={"stock": 10})

    assert response.status_code == 200
    assert response.json()["stock"] == 10
    assert response.json()["price"] == 7500


def test_product_stock_can_be_set_to_zero(client):
    response = client.patch("/products/Server/stock", json={"stock": 0})

    assert response.status_code == 200
    assert response.json()["stock"] == 0


@pytest.mark.parametrize("stock", [-1, 2.5])
def test_product_stock_must_be_a_non_negative_integer(client, stock):
    response = client.patch("/products/Server/stock", json={"stock": stock})

    assert response.status_code == 422


def test_product_stock_cannot_be_set_to_its_current_value(client):
    response = client.patch("/products/Server/stock", json={"stock": 5})

    assert response.status_code == 409
    assert "already has stock" in response.json()["detail"]


def test_missing_product_stock_update_returns_404(client):
    response = client.patch("/products/Unknown/stock", json={"stock": 10})

    assert response.status_code == 404