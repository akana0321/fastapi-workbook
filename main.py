from fastapi import FastAPI;

app = FastAPI(
  title="My FastAPI Server",
  version="0.1.0"
);

@app.get("/")
async def root():
  return { "message": "FastAPI is running" };

@app.get("/health")
async def health_check():
  return { "status": "OK" };