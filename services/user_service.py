from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.exceptions import UserAlreadyExistsError
from core.security import hash_password
from models.user import UserEntity
from repositories.user_repository import UserRepository
from schemas.user import UserCreate

class UserService:
  def __init__(self, db: Session):
    self.db = db
    self.user_repository = UserRepository(db)

  def signup(
      self,
      payload: UserCreate,
  ) -> UserEntity:
    email = str(payload.email).strip().lower()

    # Argon2 해시는 상대적으로 무거운 작업이므로 DB 트랜잭션을 열기 전에 수행한다.
    hashed_password = hash_password(
      payload.password
    )

    try:
      with self.db.begin():
        existing_user = (
          self.user_repository.find_by_email(
            email
          )
        )

      if existing_user is not None:
        raise UserAlreadyExistsError(email)
      
      user = UserEntity(
        email=email,
        hashed_password=hashed_password,
      )

      self.user_repository.add(user)

      self.db.flush()
      self.db.refresh(user)

    except IntegrityError as exc:
      # 동시에 같은 이메일로 가입하는 경우처럼 사전 조회를 통과해도
      # DB unique 제약에서 중복이 발견될 수 있다.
      raise UserAlreadyExistsError(
        email
      ) from exc
    
    return user