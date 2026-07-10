from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(
  title="My FastAPI Server",
  version="0.1.0"
)

class TodoCreate(BaseModel):
  title: str = Field(min_length=1, max_length=100)
  description: str = Field(default=None, max_length=500)

class Todo(BaseModel):
  id: int
  title: str
  description: str | None = None
  done: bool = False

class TodoUpdate(BaseModel):
  title: str | None = Field(default=None, min_length=1, max_length=100)
  description: str | None = Field(default=None, max_length=500)
  done: bool | None = None

todos: list[Todo] = []
next_todo_id = 1

@app.get("/")
async def root():
  return { "message": "FastAPI is running" }

@app.get("/health")
async def health_check():
  return { "status": "OK" }

@app.get("/todos", response_model=list[Todo])
async def get_todos():
  return todos

@app.get("/todo/{todo_id}", response_model=Todo)
async def get_todo(todo_id: int):
  for todo in todos:
    if todo.id == todo_id:
      return todo

  raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Todo not found"
  )

@app.post(
  "/todos",
  response_model=Todo,
  status_code=status.HTTP_201_CREATED
)
async def create_todo(payload: TodoCreate):
  global next_todo_id

  todo = Todo(
    id=next_todo_id,
    **payload.model_dump()
  )
  
  todos.append(todo)
  next_todo_id += 1
  
  return todo

@app.patch("/todos/{todo_id}/done", response_model=Todo)
async def complete_todo(todo_id: int):
  for todo in todos:
    if todo.id == todo_id:
      todo.done = True
      return todo

  raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Todo not found"
  )

@app.patch("/todos/{todo_id}", response_model=Todo)
async def update_todo(todo_id: int, payload: TodoUpdate):
  for todo in todos:
    if todo.id == todo_id:
      update_data = payload.model_dump(exclude_unset=True)

      for field_name, value in update_data.items():
        setattr(todo, field_name, value)
      return todo

  raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Todo not found"
  )

@app.delete(
  "/todos/{todo_id}",
  status_code=status.HTTP_204_NO_CONTENT
)
async def delete_todo(todo_id: int):
  for index,  todo in enumerate(todos):
    if todo.id == todo_id:
      todos.pop(index)
      return
    
  raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Todo not found"
  )