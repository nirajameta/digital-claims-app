import json
import logging

import redis

from app.core.config import settings

logger = logging.getLogger(settings.service_name)
CLAIM_EVENTS_CHANNEL = "claim.events"


def publish_claim_submitted(payload: dict) -> None:
    client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        client.publish(CLAIM_EVENTS_CHANNEL, json.dumps(payload))
        logger.info(
            "Published claim.submitted event",
            extra={"extra_data": {"claim_id": payload.get("claim_id")}},
        )
    except redis.RedisError:
        logger.error("Failed to publish claim event", exc_info=True)
    finally:
        client.close()
