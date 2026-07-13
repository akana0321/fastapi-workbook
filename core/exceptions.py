class TodoNotFoundError(Exception):
  def __init__(self, todo_id: int):
    self.todo_id = todo_id
    super().__init__(f"Todo not found: {todo_id}")