import sys
from pathlib import Path

for _candidate in Path(__file__).resolve().parents:
    if (_candidate / "shared").is_dir():
        sys.path.append(str(_candidate))
        break

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.session import Base, engine
from app.routers.claims import router as claims_router
from shared.logging_config import configure_logging
from shared.middleware import RequestContextMiddleware

logger = configure_logging(settings.service_name, settings.log_level)
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Insurance Claims Service", version="1.0.0")
app.add_middleware(RequestContextMiddleware, logger=logger)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(claims_router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    logger.info("Claims service started", extra={"service": settings.service_name})


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.service_name}
