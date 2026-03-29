"""Rate limiting by subscription tier using Redis."""

from datetime import datetime, timezone

import redis.asyncio as aioredis
import structlog

from app.config import get_settings
from app.models.user import SubscriptionTier, User

logger = structlog.stdlib.get_logger()

TIER_LIMITS: dict[str, int] = {
    SubscriptionTier.STARTER.value: 10,
    SubscriptionTier.PRO.value: 100,
    SubscriptionTier.AGENCY.value: 500,
    SubscriptionTier.ENTERPRISE.value: -1,  # unlimited
}


async def get_redis() -> aioredis.Redis:
    """Get a Redis connection."""
    settings = get_settings()
    return aioredis.from_url(settings.REDIS_URL, decode_responses=True)


async def check_rate_limit(user: User) -> bool:
    """Check if user has exceeded their monthly analysis limit.

    Returns True if the user is within limits, False if exceeded.
    """
    tier = user.subscription_tier.value
    limit = TIER_LIMITS.get(tier, 10)

    if limit == -1:
        return True

    r = await get_redis()
    now = datetime.now(timezone.utc)
    key = f"rate:{user.id}:{now.year}-{now.month:02d}"

    count = await r.get(key)
    current = int(count) if count else 0
    await r.close()

    return current < limit


async def increment_usage(user: User) -> int:
    """Increment the monthly analysis count for a user.

    Returns the new count.
    """
    r = await get_redis()
    now = datetime.now(timezone.utc)
    key = f"rate:{user.id}:{now.year}-{now.month:02d}"

    count = await r.incr(key)
    # Set expiry to end of next month (safe margin)
    await r.expire(key, 60 * 60 * 24 * 62)
    await r.close()

    logger.info("usage_incremented", user_id=str(user.id), count=count)
    return count


async def get_usage(user: User) -> dict:
    """Get current usage stats for a user."""
    tier = user.subscription_tier.value
    limit = TIER_LIMITS.get(tier, 10)

    r = await get_redis()
    now = datetime.now(timezone.utc)
    key = f"rate:{user.id}:{now.year}-{now.month:02d}"

    count = await r.get(key)
    current = int(count) if count else 0
    await r.close()

    return {
        "analyses_used": current,
        "analyses_limit": limit if limit != -1 else None,
        "tier": tier,
    }
