from typing import Optional

from fastapi import APIRouter, HTTPException

from backend.database import get_connection
from backend.models import InvoiceCustomerUpdate, InvoicePaymentStatusUpdate

router = APIRouter(prefix="/invoices", tags=["Invoices"])

PAYMENT_STATUSES = {"paid": "Paid", "unpaid": "Unpaid"}

BASE_QUERY = """
SELECT i.invoice_id, i.customer_id, c.company, i.amount, i.payment_status
FROM invoices i
JOIN customers c ON i.customer_id = c.customer_id
"""


@router.get("", summary="Search invoices by payment status and/or customer")
def search_invoices(
    payment_status: Optional[str] = None, customer_id: Optional[int] = None
):
    conditions, params = [], []

    if payment_status:
        normalized = PAYMENT_STATUSES.get(payment_status.strip().lower())
        if normalized is None:
            raise HTTPException(400, "Invalid payment_status. Allowed: Paid, Unpaid")
        conditions.append("i.payment_status = ?")
        params.append(normalized)
    if customer_id is not None:
        conditions.append("i.customer_id = ?")
        params.append(customer_id)

    sql = BASE_QUERY
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY i.invoice_id"

    conn = get_connection()
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    return [dict(r) for r in rows]


@router.get("/{invoice_id}", summary="Get one invoice by ID")
def get_invoice(invoice_id: int):
    conn = get_connection()
    try:
        row = conn.execute(
            BASE_QUERY + " WHERE i.invoice_id = ?", (invoice_id,)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(404, f"Invoice {invoice_id} not found")
    return dict(row)


@router.patch(
    "/{invoice_id}/payment-status",
    summary="Update an invoice's payment status (WRITE)",
)
def update_invoice_payment_status(
    invoice_id: int, body: InvoicePaymentStatusUpdate
):
    conn = get_connection()
    try:
        invoice = conn.execute(
            "SELECT payment_status FROM invoices WHERE invoice_id = ?",
            (invoice_id,),
        ).fetchone()
        if invoice is None:
            raise HTTPException(404, f"Invoice {invoice_id} not found")

        current_status = invoice["payment_status"]
        if current_status == body.payment_status:
            raise HTTPException(
                409,
                f"Invoice {invoice_id} already has payment status "
                f"'{body.payment_status}'",
            )
        if current_status == "Paid":
            raise HTTPException(
                409, "Paid invoices cannot be changed back to Unpaid"
            )
        if body.payment_status != "Paid":
            raise HTTPException(
                409, "Unpaid invoices can only transition to Paid"
            )

        conn.execute(
            "UPDATE invoices SET payment_status = ? WHERE invoice_id = ?",
            (body.payment_status, invoice_id),
        )
        conn.commit()
        row = conn.execute(
            BASE_QUERY + " WHERE i.invoice_id = ?", (invoice_id,)
        ).fetchone()
    finally:
        conn.close()
    return dict(row)


@router.patch(
    "/{invoice_id}/customer",
    summary="Reassign an invoice to a customer (WRITE)",
)
def update_invoice_customer(invoice_id: int, body: InvoiceCustomerUpdate):
    conn = get_connection()
    try:
        invoice = conn.execute(
            "SELECT customer_id FROM invoices WHERE invoice_id = ?",
            (invoice_id,),
        ).fetchone()
        if invoice is None:
            raise HTTPException(404, f"Invoice {invoice_id} not found")

        customer = conn.execute(
            "SELECT 1 FROM customers WHERE customer_id = ?",
            (body.customer_id,),
        ).fetchone()
        if customer is None:
            raise HTTPException(404, f"Customer {body.customer_id} not found")
        if invoice["customer_id"] == body.customer_id:
            raise HTTPException(
                409,
                f"Invoice {invoice_id} already belongs to customer "
                f"{body.customer_id}",
            )

        conn.execute(
            "UPDATE invoices SET customer_id = ? WHERE invoice_id = ?",
            (body.customer_id, invoice_id),
        )
        conn.commit()
        row = conn.execute(
            BASE_QUERY + " WHERE i.invoice_id = ?", (invoice_id,)
        ).fetchone()
    finally:
        conn.close()
    return dict(row)