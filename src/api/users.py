"""User API route handlers."""

from fastapi import APIRouter, HTTPException

from src.schemas.users import UserCreate, UserResponse
from src.services.user_service import UserService

router = APIRouter()
service = UserService()


@router.post("/", response_model=UserResponse, status_code=201)
def create_user(payload: UserCreate):
    return service.create(payload)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: str):
    user = service.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/", response_model=list[UserResponse])
def list_users():
    return service.list_all()
