"""Order service — FastAPI application."""

from fastapi import FastAPI

from src.api.orders import router as orders_router
from src.api.users import router as users_router

app = FastAPI(title="Order Service", version="0.1.0")

app.include_router(orders_router, prefix="/api/orders", tags=["orders"])
app.include_router(users_router, prefix="/api/users", tags=["users"])


@app.get("/health")
def health():
    return {"status": "ok"}
