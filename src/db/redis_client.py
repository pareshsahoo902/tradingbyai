import redis.asyncio as redis
from src.config import config

# Create async redis client
redis_client = redis.from_url(config.settings.redis_url, decode_responses=True)

async def get_redis():
    return redis_client