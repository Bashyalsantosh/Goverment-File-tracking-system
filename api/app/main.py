from fastapi import FastAPI, HTTPException
from redis import Redis
from sqlalchemy import text

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.db.session import engine

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Government File Tracking and Officer Accountability Management System",
)

register_exception_handlers(app)

app.include_router(
    api_router,
    prefix=settings.api_v1_prefix,
)


@app.get("/", tags=["Root"])
def root():
    return {
        "application": settings.app_name,
        "status": "running",
        "environment": settings.app_env,
    }


@app.get(f"{settings.api_v1_prefix}/health/live", tags=["Health"])
def liveness():
    return {"status": "alive"}


@app.get(f"{settings.api_v1_prefix}/health/ready", tags=["Health"])
def readiness():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        redis_client = Redis.from_url(
            settings.redis_url,
            socket_connect_timeout=2,
        )
        try:
            redis_client.ping()
        finally:
            redis_client.close()

        return {
            "status": "ready",
            "database": "connected",
            "redis": "connected",
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="A required dependency is unavailable",
        ) from exc
