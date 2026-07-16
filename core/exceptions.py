class TodoNotFoundError(Exception):
  def __init__(self, todo_id: int):
    self.todo_id = todo_id
    super().__init__(f"Todo not found: {todo_id}")

class UserAlreadyExistsError(Exception):
  def __init__(self, email: str):
    self.email = email
    super().__init__(
      f"User already exists: {email}"
    )