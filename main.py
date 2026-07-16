from fastapi import FastAPI

from core.exception_handlers import register_exception_handlers
from routers.auth import router as auth_router
from routers.todos import router as todos_router

app = FastAPI(
  title="My FastAPI Application",
  version="0.1.0",
)

register_exception_handlers(app)

@app.get("/")
async def root():
  return {"message": "FastAPI is running"}

@app.get("/health")
async def health_check():
  return {"status": "ok"}

app.include_router(todos_router)
app.include_router(auth_router)