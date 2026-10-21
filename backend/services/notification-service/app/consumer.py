import asyncio
import json
import logging
from uuid import UUID

import redis

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.notification import Notification
from shared.sanitize import sanitize_text

logger = logging.getLogger(settings.service_name)
CHANNEL = "claim.events"


def _persist(payload: dict) -> None:
    db = SessionLocal()
    try:
        notification = Notification(
            user_id=UUID(payload["user_id"]),
            claim_id=UUID(payload["claim_id"]) if payload.get("claim_id") else None,
            title=sanitize_text(payload.get("title") or "Claim update", max_length=160),
            message=sanitize_text(payload.get("message") or "", max_length=2000),
            is_read=False,
        )
        db.add(notification)
        db.commit()
        logger.info(
            "Stored claim confirmation notification",
            extra={"user_id": payload.get("user_id"), "extra_data": {"claim_id": payload.get("claim_id")}},
        )
    except Exception:
        db.rollback()
        logger.error("Failed to persist notification", exc_info=True)
    finally:
        db.close()


def _listen() -> None:
    client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    pubsub = client.pubsub()
    pubsub.subscribe(CHANNEL)
    logger.info("Subscribed to claim.events")
    for message in pubsub.listen():
        if message.get("type") != "message":
            continue
        try:
            payload = json.loads(message["data"])
        except json.JSONDecodeError:
            logger.error("Invalid event payload")
            continue
        if payload.get("type") == "claim.submitted":
            _persist(payload)


async def start_consumer() -> None:
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, _listen)
