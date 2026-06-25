import hashlib
import json
from typing import Any

import redis

from app.config import settings


class CacheService:
    def __init__(self) -> None:
        self._client: redis.Redis | None = None

    @property
    def client(self) -> redis.Redis:
        if self._client is None:
            self._client = redis.from_url(settings.redis_url, decode_responses=True)
        return self._client

    def _key(self, user_id: int, sql: str, filters: list[dict[str, Any]] | None = None) -> str:
        payload = json.dumps({"sql": sql, "filters": filters or []}, sort_keys=True)
        digest = hashlib.sha256(payload.encode()).hexdigest()
        return f"query:{user_id}:{digest}"

    def get_query_result(
        self, user_id: int, sql: str, filters: list[dict[str, Any]] | None = None
    ) -> dict[str, Any] | None:
        try:
            raw = self.client.get(self._key(user_id, sql, filters))
            return json.loads(raw) if raw else None
        except redis.RedisError:
            return None

    def set_query_result(
        self,
        user_id: int,
        sql: str,
        result: dict[str, Any],
        filters: list[dict[str, Any]] | None = None,
    ) -> None:
        try:
            self.client.setex(
                self._key(user_id, sql, filters),
                settings.query_cache_ttl_seconds,
                json.dumps(result),
            )
        except redis.RedisError:
            pass

    def invalidate_user(self, user_id: int) -> None:
        try:
            for key in self.client.scan_iter(match=f"query:{user_id}:*"):
                self.client.delete(key)
        except redis.RedisError:
            pass


cache_service = CacheService()
