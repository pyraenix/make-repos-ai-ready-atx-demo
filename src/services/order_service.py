"""Order business logic."""

import uuid
from datetime import datetime, timezone

import structlog

from src.schemas.orders import OrderCreate

logger = structlog.get_logger()


class OrderService:
    def __init__(self):
        self._orders: dict[str, dict] = {}

    def create(self, payload: OrderCreate) -> dict:
        order = {
            "id": str(uuid.uuid4()),
            "customer_id": payload.customer_id,
            "product": payload.product,
            "quantity": payload.quantity,
            "total": payload.total,
            "status": "pending",
            "created_at": datetime.now(timezone.utc),
            "cancelled_at": None,
        }
        self._orders[order["id"]] = order
        logger.info("order_created", order_id=order["id"], customer=payload.customer_id)
        return order

    def get(self, order_id: str) -> dict | None:
        return self._orders.get(order_id)

    def list_all(self) -> list[dict]:
        return list(self._orders.values())

    def cancel(self, order_id: str) -> dict | None:
        order = self._orders.get(order_id)
        if not order:
            return None
        order["status"] = "cancelled"
        order["cancelled_at"] = datetime.now(timezone.utc)
        logger.info("order_cancelled", order_id=order_id)
        return order
