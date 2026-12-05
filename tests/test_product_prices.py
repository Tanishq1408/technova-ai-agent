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
            stock INTEGER NOT NULL,
            price REAL NOT NULL
        );

        INSERT INTO products VALUES ('Keyboard', 50, 75);
    """)
    conn.commit()
    conn.close()

    monkeypatch.setattr(backend.database, "DB_PATH", db_path)
    with TestClient(app) as test_client:
        yield test_client


def test_product_price_can_be_updated_without_changing_stock(client):
    response = client.patch(
        "/products/Keyboard/price", json={"price": 80}
    )

    assert response.status_code == 200
    assert response.json()["price"] == 80
    assert response.json()["stock"] == 50


@pytest.mark.parametrize("price", [0, -1])
def test_product_price_must_be_positive(client, price):
    response = client.patch(
        "/products/Keyboard/price", json={"price": price}
    )

    assert response.status_code == 422


def test_product_price_cannot_be_set_to_its_current_value(client):
    response = client.patch(
        "/products/Keyboard/price", json={"price": 75}
    )

    assert response.status_code == 409
    assert "already has price" in response.json()["detail"]


def test_missing_product_price_update_returns_404(client):
    response = client.patch(
        "/products/Unknown/price", json={"price": 80}
    )

    assert response.status_code == 404