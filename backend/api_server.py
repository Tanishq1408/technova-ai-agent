from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.routes import customers, orders, products, invoices

app = FastAPI(
    title="TechNova GmbH Enterprise API",
    description="Simulated enterprise software API (fictional data).",
    version="1.0.0",
)

app.include_router(customers.router)
app.include_router(orders.router)
app.include_router(products.router)
app.include_router(invoices.router)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": str(exc.detail), "errors": []},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for item in exc.errors():
        errors.append({
            "field": ".".join(str(part) for part in item["loc"][1:]),
            "message": item["msg"],
            "type": item["type"],
        })
    return JSONResponse(
        status_code=422,
        content={"detail": "Request validation failed", "errors": errors},
    )


@app.get("/", tags=["Health"])
def health():
    return {"service": "TechNova Enterprise API", "status": "running"}