from typing import Annotated

from fastapi import APIRouter, Depends, status

from dependencies import get_user_service
from schemas.user import User, UserCreate
from services.user_service import UserService

router = APIRouter(
  prefix="/auth",
  tags=["auth"],
)

UserServiceDep = Annotated[
  UserService,
  Depends(get_user_service),
]

@router.post(
  "/signup",
  response_model=User,
  status_code=status.HTTP_201_CREATED,
)
def signup(
  payload: UserCreate,
  user_service: UserServiceDep,
):
  return user_service.signup(payload)