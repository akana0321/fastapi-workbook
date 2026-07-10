from fastapi import FastAPI

from database import create_tables
from routers.todos import router as todos_router

create_tables()

app = FastAPI(
  title="My FastAPI Application",
  version="0.1.0",
)

@app.get("/")
async def root():
  return {"message": "FastAPI is running"}

@app.get("/health")
async def health_check():
  return {"status": "ok"}

app.include_router(todos_router)