from fastapi import FastAPI

from app.config import settings

app = FastAPI(title=settings.PROJECT_NAME, version="0.1.0")


@app.get("/health")
def health():
    """Liveness check for development and orchestration."""
    return {"status": "ok"}
