from typing import Optional

from fastapi import APIRouter, HTTPException

from backend.database import escape_like, get_connection
from backend.models import ProductPriceUpdate, ProductStockUpdate

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", summary="List products, optionally filtered by name or low stock")
def search_products(name: Optional[str] = None, stock_below: Optional[int] = None):
    """stock_below=10 returns products with stock strictly less than 10."""
    conditions, params = [], []

    if name:
        conditions.append("name LIKE ? ESCAPE '\\'")
        params.append(escape_like(name))
    if stock_below is not None:
        conditions.append("stock < ?")
        params.append(stock_below)

    sql = "SELECT * FROM products"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY name"

    conn = get_connection()
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    return [dict(r) for r in rows]


@router.get("/{name}", summary="Get one product (check inventory) by exact name")
def get_product(name: str):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM products WHERE name = ? COLLATE NOCASE", (name.strip(),)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(404, f"Product '{name}' not found")
    return dict(row)


@router.patch("/{name}/price", summary="Update a product's price (WRITE)")
def update_product_price(name: str, body: ProductPriceUpdate):
    conn = get_connection()
    try:
        product = conn.execute(
            "SELECT name, price FROM products WHERE name = ? COLLATE NOCASE",
            (name.strip(),),
        ).fetchone()
        if product is None:
            raise HTTPException(404, f"Product '{name}' not found")
        if product["price"] == body.price:
            raise HTTPException(
                409,
                f"Product '{product['name']}' already has price EUR {body.price:.2f}",
            )

        conn.execute(
            "UPDATE products SET price = ? WHERE name = ?",
            (body.price, product["name"]),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM products WHERE name = ?", (product["name"],)
        ).fetchone()
    finally:
        conn.close()
    return dict(row)


@router.patch("/{name}/stock", summary="Update a product's stock (WRITE)")
def update_product_stock(name: str, body: ProductStockUpdate):
    conn = get_connection()
    try:
        product = conn.execute(
            "SELECT name, stock FROM products WHERE name = ? COLLATE NOCASE",
            (name.strip(),),
        ).fetchone()
        if product is None:
            raise HTTPException(404, f"Product '{name}' not found")
        if product["stock"] == body.stock:
            raise HTTPException(
                409,
                f"Product '{product['name']}' already has stock {body.stock}",
            )

        conn.execute(
            "UPDATE products SET stock = ? WHERE name = ?",
            (body.stock, product["name"]),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM products WHERE name = ?", (product["name"],)
        ).fetchone()
    finally:
        conn.close()
    return dict(row)