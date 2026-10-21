import asyncio
import sys
from pathlib import Path

for _candidate in Path(__file__).resolve().parents:
    if (_candidate / "shared").is_dir():
        sys.path.append(str(_candidate))
        break

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.consumer import start_consumer
from app.core.config import settings
from app.db.session import Base, engine
from app.routers.notifications import router as notifications_router
from shared.logging_config import configure_logging
from shared.middleware import RequestContextMiddleware

logger = configure_logging(settings.service_name, settings.log_level)

app = FastAPI(title="Insurance Notification Service", version="1.0.0")
app.add_middleware(RequestContextMiddleware, logger=logger)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(notifications_router)


@app.on_event("startup")
async def on_startup():
    Base.metadata.create_all(bind=engine)
    asyncio.create_task(start_consumer())
    logger.info("Notification service started", extra={"service": settings.service_name})


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.service_name}
