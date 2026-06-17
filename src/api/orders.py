"""Order API route handlers."""

from fastapi import APIRouter, HTTPException

from src.schemas.orders import OrderCreate, OrderResponse
from src.services.order_service import OrderService

router = APIRouter()
service = OrderService()


@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(payload: OrderCreate):
    return service.create(payload)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: str):
    order = service.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.get("/", response_model=list[OrderResponse])
def list_orders():
    return service.list_all()


@router.patch("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(order_id: str):
    order = service.cancel(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
