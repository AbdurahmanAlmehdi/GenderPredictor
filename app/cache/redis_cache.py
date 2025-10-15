

import json
import logging
from typing import Optional
import redis
from redis.exceptions import RedisError

from app.config import settings
from app.core.predictor import PredictionResult


logger = logging.getLogger(__name__)


class RedisCache:

    def __init__(
        self,
        host: str = None,
        port: int = None,
        db: int = None,
        ttl: int = 3600
    ):

        self.host = host or settings.redis_host
        self.port = port or settings.redis_port
        self.db = db or settings.redis_db
        self.ttl = ttl
        self.enabled = settings.redis_enabled
        self.client = None
        
        if self.enabled:
            self._connect()
    
    def _connect(self):

        try:
            self.client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )

            self.client.ping()
            logger.info(f'Connected to Redis at {self.host}:{self.port}')
        except RedisError as e:
            logger.error(f'Failed to connect to Redis: {e}')
            logger.warning('Cache will be disabled')
            self.enabled = False
            self.client = None
    
    def _make_key(self, name: str, threshold: float, language_hint: Optional[str]) -> str:
  
        return f'gender:prediction:{name}:{threshold}:{language_hint}'
    
    def get(
        self,
        name: str,
        threshold: float,
        language_hint: Optional[str] = None
    ) -> Optional[PredictionResult]:
        if not self.enabled or not self.client:
            return None
        
        try:
            key = self._make_key(name, threshold, language_hint)
            cached_data = self.client.get(key)
            
            if cached_data:
                data = json.loads(cached_data)
                return PredictionResult(**data)
            
            return None
            
        except (RedisError, json.JSONDecodeError) as e:
            logger.warning(f'Cache get error: {e}')
            return None
    
    def set(
        self,
        name: str,
        threshold: float,
        result: PredictionResult,
        language_hint: Optional[str] = None
    ):

        if not self.enabled or not self.client:
            return
        
        try:
            key = self._make_key(name, threshold, language_hint)
            

            data = {
                'input_name': result.input_name,
                'gender': result.gender,
                'confidence': result.confidence,
                'language': result.language,
                'matched_name': result.matched_name,
                'frequency': result.frequency,
            }
            

            self.client.setex(
                key,
                self.ttl,
                json.dumps(data)
            )
            
        except (RedisError, json.JSONEncodeError) as e:
            logger.warning(f'Cache set error: {e}')
    
    def clear(self):

        if not self.enabled or not self.client:
            return
        
        try:

            keys = self.client.keys('gender:prediction:*')
            if keys:
                self.client.delete(*keys)
                logger.info(f'Cleared {len(keys)} cached predictions')
        except RedisError as e:
            logger.warning(f'Cache clear error: {e}')
    
    def get_stats(self) -> dict:

        if not self.enabled or not self.client:
            return {
                'enabled': False,
                'connected': False
            }
        
        try:
            info = self.client.info('stats')
            keys_count = len(self.client.keys('gender:prediction:*'))
            
            return {
                'enabled': True,
                'connected': True,
                'total_keys': keys_count,
                'total_commands_processed': info.get('total_commands_processed', 0),
                'keyspace_hits': info.get('keyspace_hits', 0),
                'keyspace_misses': info.get('keyspace_misses', 0),
            }
        except RedisError as e:
            logger.warning(f'Failed to get cache stats: {e}')
            return {
                'enabled': True,
                'connected': False
            }
    
    def close(self):

        if self.client:
            self.client.close()
            logger.info('Redis connection closed')



cache = RedisCache() if settings.redis_enabled else None

