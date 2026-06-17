"""User business logic."""

import uuid

import structlog

from src.schemas.users import UserCreate

logger = structlog.get_logger()


class UserService:
    def __init__(self):
        self._users: dict[str, dict] = {}

    def create(self, payload: UserCreate) -> dict:
        user = {"id": str(uuid.uuid4()), "name": payload.name, "email": payload.email}
        self._users[user["id"]] = user
        logger.info("user_created", user_id=user["id"])
        return user

    def get(self, user_id: str) -> dict | None:
        return self._users.get(user_id)

    def list_all(self) -> list[dict]:
        return list(self._users.values())
