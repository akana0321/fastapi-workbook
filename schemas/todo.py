from pydantic import BaseModel, Field

class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default=None, max_length=500)

class TodoUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    done: bool | None = None

class Todo(BaseModel):
    id: int
    title: str
    description: str | None = None
    done: bool = False