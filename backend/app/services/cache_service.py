import time
import json
from typing import Optional, Any
from app.config import settings


class CacheService:
    """
    Multi-tier Cache Service:
    - Tier 1: Upstash Cloud Redis (if REDIS_URL is configured)
    - Tier 2: High-speed In-Memory TTL Cache (<1ms latency)
    """
    def __init__(self):
        self._memory_cache = {}
        self._redis_client = None
        self._init_redis()

    def _init_redis(self):
        if settings.REDIS_URL:
            try:
                import redis
                self._redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
                self._redis_client.ping()
            except Exception:
                self._redis_client = None

    async def get(self, key: str) -> Optional[Any]:
        # Check cloud Redis first if available
        if self._redis_client:
            try:
                val = self._redis_client.get(key)
                if val:
                    return json.loads(val)
            except Exception:
                pass

        # Check in-memory TTL cache
        item = self._memory_cache.get(key)
        if item:
            expires_at, data = item
            if time.time() < expires_at:
                return data
            else:
                del self._memory_cache[key]
        return None

    async def set(self, key: str, value: Any, ttl: int = 60):
        # Set to cloud Redis if available
        if self._redis_client:
            try:
                self._redis_client.set(key, json.dumps(value, ensure_ascii=False), ex=ttl)
            except Exception:
                pass

        # Always store in memory cache
        self._memory_cache[key] = (time.time() + ttl, value)

    async def delete(self, key: str):
        if self._redis_client:
            try:
                self._redis_client.delete(key)
            except Exception:
                pass
        self._memory_cache.pop(key, None)


cache_service = CacheService()
