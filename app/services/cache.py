import hashlib
import json
from typing import Any, Dict, Optional

import redis.asyncio as redis

from app.core.config import settings


class CacheService:
    def __init__(self):
        self.redis = None

    async def connect(self):
        if not self.redis:
            self.redis = await redis.from_url(
                settings.redis_url, encoding="utf-8", decode_responses=True
            )

    async def close(self):
        if self.redis:
            await self.redis.close()

    def _generate_key(self, params: Dict[str, Any], language: str) -> str:
        params_str = json.dumps(params, sort_keys=True)
        hash_str = hashlib.md5(params_str.encode()).hexdigest()[:16]
        return f"search:{hash_str}:{language}"

    async def get(self, params: Dict[str, Any], language: str) -> Optional[Dict]:
        await self.connect()
        key = self._generate_key(params, language)
        cached = await self.redis.get(key)
        if cached:
            return json.loads(cached)
        return None

    async def set(self, params: Dict[str, Any], language: str, data: Dict, ttl: int = 300):
        await self.connect()
        key = self._generate_key(params, language)
        await self.redis.setex(key, ttl, json.dumps(data))

    async def invalidate_by_category(self, category: str):
        await self.connect()
        pattern = f"search:*"
        keys = await self.redis.keys(pattern)
        if keys:
            await self.redis.delete(*keys)


cache_service = CacheService()
