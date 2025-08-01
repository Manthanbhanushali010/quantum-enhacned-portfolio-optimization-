"""
Redis Caching Strategy for Quantum Portfolio Optimization

This module implements a comprehensive caching strategy for:
- Real-time market data
- Quantum computation results
- User session management
- API response caching
- Portfolio optimization results
- Risk calculations
"""

import json
import pickle
import hashlib
from typing import Any, Dict, List, Optional, Union, Tuple
from datetime import datetime, timedelta
import redis
import structlog
from functools import wraps
import asyncio
from app.core.config import settings

logger = structlog.get_logger()

class RedisCacheManager:
    """
    Comprehensive Redis cache manager for quantum portfolio optimization
    """
    
    def __init__(self, redis_url: str = None):
        """Initialize Redis connection"""
        self.redis_url = redis_url or settings.REDIS_URL
        self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
        self.redis_binary = redis.from_url(self.redis_url, decode_responses=False)
        
        # Cache key prefixes for different data types
        self.prefixes = {
            'market_data': 'market:',
            'quantum_results': 'quantum:',
            'user_sessions': 'session:',
            'api_responses': 'api:',
            'portfolio_cache': 'portfolio:',
            'risk_calculations': 'risk:',
            'optimization_results': 'optimize:',
            'asset_data': 'asset:',
            'user_preferences': 'prefs:',
            'quantum_status': 'qstatus:'
        }
        
        # Cache TTL settings (in seconds)
        self.ttl_settings = {
            'market_data': 300,  # 5 minutes for real-time data
            'quantum_results': 3600,  # 1 hour for quantum computations
            'user_sessions': 86400,  # 24 hours for sessions
            'api_responses': 1800,  # 30 minutes for API responses
            'portfolio_cache': 600,  # 10 minutes for portfolio data
            'risk_calculations': 1800,  # 30 minutes for risk metrics
            'optimization_results': 7200,  # 2 hours for optimization results
            'asset_data': 3600,  # 1 hour for asset information
            'user_preferences': 86400,  # 24 hours for user preferences
            'quantum_status': 60  # 1 minute for quantum status
        }
        
        logger.info("Redis cache manager initialized", redis_url=self.redis_url)
    
    def _get_cache_key(self, prefix: str, identifier: str) -> str:
        """Generate cache key with prefix"""
        return f"{self.prefixes[prefix]}{identifier}"
    
    def _serialize_data(self, data: Any) -> str:
        """Serialize data for caching"""
        try:
            return json.dumps(data, default=str)
        except (TypeError, ValueError):
            # Fallback to pickle for complex objects
            return pickle.dumps(data).hex()
    
    def _deserialize_data(self, data: str, use_pickle: bool = False) -> Any:
        """Deserialize cached data"""
        try:
            if use_pickle:
                return pickle.loads(bytes.fromhex(data))
            return json.loads(data)
        except (json.JSONDecodeError, ValueError):
            # Try pickle if JSON fails
            try:
                return pickle.loads(bytes.fromhex(data))
            except:
                return None
    
    # ============================================================================
    # MARKET DATA CACHING
    # ============================================================================
    
    def cache_market_data(self, symbol: str, data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache real-time market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        ttl = ttl or self.ttl_settings['market_data']
        
        try:
            serialized_data = self._serialize_data(data)
            result = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Also cache in a sorted set for time-series data
            timestamp = datetime.now().timestamp()
            self.redis_client.zadd(f"{cache_key}:history", {serialized_data: timestamp})
            
            # Keep only last 1000 data points
            self.redis_client.zremrangebyrank(f"{cache_key}:history", 0, -1001)
            
            logger.debug("Market data cached", symbol=symbol, ttl=ttl)
            return result
        except Exception as e:
            logger.error("Failed to cache market data", symbol=symbol, error=str(e))
            return False
    
    def get_market_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                return self._deserialize_data(data)
            return None
        except Exception as e:
            logger.error("Failed to retrieve market data", symbol=symbol, error=str(e))
            return None
    
    def get_market_data_history(self, symbol: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get historical market data from cache"""
        cache_key = self._get_cache_key('market_data', f"{symbol}:history")
        
        try:
            # Get recent data points
            data_points = self.redis_client.zrevrange(cache_key, 0, limit - 1)
            return [self._deserialize_data(dp) for dp in data_points if dp]
        except Exception as e:
            logger.error("Failed to retrieve market data history", symbol=symbol, error=str(e))
            return []
    
    # ============================================================================
    # QUANTUM COMPUTATION CACHING
    # ============================================================================
    
    def cache_quantum_result(self, session_id: str, result: Dict[str, Any], ttl: int = None) -> bool:
        """Cache quantum computation results"""
        cache_key = self._get_cache_key('quantum_results', session_id)
        ttl = ttl or self.ttl_settings['quantum_results']
        
        try:
            # Add metadata
            result['cached_at'] = datetime.now().isoformat()
            result['ttl'] = ttl
            
            serialized_data = self._serialize_data(result)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Track quantum session in a set
            self.redis_client.sadd('quantum_sessions:active', session_id)
            
            logger.debug("Quantum result cached", session_id=session_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache quantum result", session_id=session_id, error=str(e))
            return False
    
    def get_quantum_result(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached quantum computation result"""
        cache_key = self._get_cache_key('quantum_results', session_id)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                result = self._deserialize_data(data)
                # Remove from active sessions if expired
                if not result:
                    self.redis_client.srem('quantum_sessions:active', session_id)
                return result
            return None
        except Exception as e:
            logger.error("Failed to retrieve quantum result", session_id=session_id, error=str(e))
            return None
    
    def cache_optimization_result(self, portfolio_id: str, algorithm: str, result: Dict[str, Any], ttl: int = None) -> bool:
        """Cache portfolio optimization results"""
        cache_key = self._get_cache_key('optimization_results', f"{portfolio_id}:{algorithm}")
        ttl = ttl or self.ttl_settings['optimization_results']
        
        try:
            result['cached_at'] = datetime.now().isoformat()
            result['algorithm'] = algorithm
            result['portfolio_id'] = portfolio_id
            
            serialized_data = self._serialize_data(result)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Track optimization runs
            self.redis_client.zadd('optimization_runs:recent', {portfolio_id: datetime.now().timestamp()})
            
            logger.debug("Optimization result cached", portfolio_id=portfolio_id, algorithm=algorithm)
            return success
        except Exception as e:
            logger.error("Failed to cache optimization result", portfolio_id=portfolio_id, error=str(e))
            return False
    
    # ============================================================================
    # USER SESSION MANAGEMENT
    # ============================================================================
    
    def cache_user_session(self, user_id: str, session_data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache user session data"""
        cache_key = self._get_cache_key('user_sessions', user_id)
        ttl = ttl or self.ttl_settings['user_sessions']
        
        try:
            session_data['last_activity'] = datetime.now().isoformat()
            session_data['expires_at'] = (datetime.now() + timedelta(seconds=ttl)).isoformat()
            
            serialized_data = self._serialize_data(session_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Track active users
            self.redis_client.zadd('users:active', {user_id: datetime.now().timestamp()})
            
            logger.debug("User session cached", user_id=user_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache user session", user_id=user_id, error=str(e))
            return False
    
    def get_user_session(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached user session"""
        cache_key = self._get_cache_key('user_sessions', user_id)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                session_data = self._deserialize_data(data)
                # Update last activity
                session_data['last_activity'] = datetime.now().isoformat()
                self.cache_user_session(user_id, session_data)
                return session_data
            return None
        except Exception as e:
            logger.error("Failed to retrieve user session", user_id=user_id, error=str(e))
            return None
    
    def invalidate_user_session(self, user_id: str) -> bool:
        """Invalidate user session"""
        cache_key = self._get_cache_key('user_sessions', user_id)
        
        try:
            self.redis_client.delete(cache_key)
            self.redis_client.zrem('users:active', user_id)
            logger.debug("User session invalidated", user_id=user_id)
            return True
        except Exception as e:
            logger.error("Failed to invalidate user session", user_id=user_id, error=str(e))
            return False
    
    # ============================================================================
    # API RESPONSE CACHING
    # ============================================================================
    
    def cache_api_response(self, endpoint: str, params: Dict[str, Any], response: Any, ttl: int = None) -> bool:
        """Cache API response"""
        # Create hash of endpoint and parameters
        cache_key_data = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        cache_hash = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_key = self._get_cache_key('api_responses', cache_hash)
        
        ttl = ttl or self.ttl_settings['api_responses']
        
        try:
            cache_data = {
                'endpoint': endpoint,
                'params': params,
                'response': response,
                'cached_at': datetime.now().isoformat(),
                'ttl': ttl
            }
            
            serialized_data = self._serialize_data(cache_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("API response cached", endpoint=endpoint, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache API response", endpoint=endpoint, error=str(e))
            return False
    
    def get_api_response(self, endpoint: str, params: Dict[str, Any]) -> Optional[Any]:
        """Retrieve cached API response"""
        cache_key_data = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        cache_hash = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_key = self._get_cache_key('api_responses', cache_hash)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                cache_data = self._deserialize_data(data)
                return cache_data.get('response')
            return None
        except Exception as e:
            logger.error("Failed to retrieve API response", endpoint=endpoint, error=str(e))
            return None
    
    # ============================================================================
    # PORTFOLIO AND RISK CACHING
    # ============================================================================
    
    def cache_portfolio_data(self, portfolio_id: str, data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache portfolio data"""
        cache_key = self._get_cache_key('portfolio_cache', portfolio_id)
        ttl = ttl or self.ttl_settings['portfolio_cache']
        
        try:
            data['cached_at'] = datetime.now().isoformat()
            serialized_data = self._serialize_data(data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("Portfolio data cached", portfolio_id=portfolio_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache portfolio data", portfolio_id=portfolio_id, error=str(e))
            return False
    
    def cache_risk_calculation(self, portfolio_id: str, risk_data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache risk calculation results"""
        cache_key = self._get_cache_key('risk_calculations', portfolio_id)
        ttl = ttl or self.ttl_settings['risk_calculations']
        
        try:
            risk_data['cached_at'] = datetime.now().isoformat()
            serialized_data = self._serialize_data(risk_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("Risk calculation cached", portfolio_id=portfolio_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache risk calculation", portfolio_id=portfolio_id, error=str(e))
            return False
    
    # ============================================================================
    # QUANTUM STATUS CACHING
    # ============================================================================
    
    def cache_quantum_status(self, backend_name: str, status_data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache quantum computing status"""
        cache_key = self._get_cache_key('quantum_status', backend_name)
        ttl = ttl or self.ttl_settings['quantum_status']
        
        try:
            status_data['last_updated'] = datetime.now().isoformat()
            serialized_data = self._serialize_data(status_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("Quantum status cached", backend=backend_name, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache quantum status", backend=backend_name, error=str(e))
            return False
    
    def get_quantum_status(self, backend_name: str) -> Optional[Dict[str, Any]]:
        """Get cached quantum status"""
        cache_key = self._get_cache_key('quantum_status', backend_name)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                return self._deserialize_data(data)
            return None
        except Exception as e:
            logger.error("Failed to retrieve quantum status", backend=backend_name, error=str(e))
            return None
    
    # ============================================================================
    # CACHE MANAGEMENT AND UTILITIES
    # ============================================================================
    
    def clear_cache_by_pattern(self, pattern: str) -> int:
        """Clear cache entries matching a pattern"""
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                logger.info("Cache cleared by pattern", pattern=pattern, deleted_count=deleted)
                return deleted
            return 0
        except Exception as e:
            logger.error("Failed to clear cache by pattern", pattern=pattern, error=str(e))
            return 0
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            stats = {
                'total_keys': self.redis_client.dbsize(),
                'memory_usage': self.redis_client.info('memory'),
                'active_users': self.redis_client.zcard('users:active'),
                'active_quantum_sessions': self.redis_client.scard('quantum_sessions:active'),
                'recent_optimizations': self.redis_client.zcard('optimization_runs:recent')
            }
            return stats
        except Exception as e:
            logger.error("Failed to get cache stats", error=str(e))
            return {}
    
    def health_check(self) -> bool:
        """Check Redis connection health"""
        try:
            self.redis_client.ping()
            return True
        except Exception as e:
            logger.error("Redis health check failed", error=str(e))
            return False
    
    def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions and data"""
        try:
            # Remove expired user sessions
            expired_users = self.redis_client.zrangebyscore('users:active', 0, 
                                                          (datetime.now() - timedelta(hours=24)).timestamp())
            if expired_users:
                self.redis_client.zrem('users:active', *expired_users)
            
            # Remove old optimization runs (keep last 1000)
            optimization_count = self.redis_client.zcard('optimization_runs:recent')
            if optimization_count > 1000:
                self.redis_client.zremrangebyrank('optimization_runs:recent', 0, optimization_count - 1001)
            
            logger.info("Cache cleanup completed", expired_users=len(expired_users))
            return len(expired_users)
        except Exception as e:
            logger.error("Failed to cleanup expired sessions", error=str(e))
            return 0

# ============================================================================
# CACHE DECORATORS
# ============================================================================

def cache_result(cache_type: str, key_func=None, ttl: int = None):
    """
    Decorator for caching function results
    
    Args:
        cache_type: Type of cache ('api_responses', 'quantum_results', etc.)
        key_func: Function to generate cache key from function arguments
        ttl: Time to live in seconds
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get cache manager instance
            cache_manager = RedisCacheManager()
            
            # Generate cache key
            if key_func:
                cache_key = key_func(*args, **kwargs)
            else:
                # Default key generation
                key_parts = [func.__name__] + [str(arg) for arg in args] + [f"{k}:{v}" for k, v in sorted(kwargs.items())]
                cache_key = hashlib.md5(":".join(key_parts).encode()).hexdigest()
            
            # Try to get from cache
            if cache_type == 'api_responses':
                cached_result = cache_manager.get_api_response(func.__name__, kwargs)
            elif cache_type == 'quantum_results':
                cached_result = cache_manager.get_quantum_result(cache_key)
            else:
                cached_result = cache_manager.redis_client.get(cache_manager._get_cache_key(cache_type, cache_key))
                if cached_result:
                    cached_result = cache_manager._deserialize_data(cached_result)
            
            if cached_result is not None:
                logger.debug("Cache hit", function=func.__name__, cache_type=cache_type)
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            
            # Cache the result
            if cache_type == 'api_responses':
                cache_manager.cache_api_response(func.__name__, kwargs, result, ttl)
            elif cache_type == 'quantum_results':
                cache_manager.cache_quantum_result(cache_key, result, ttl)
            else:
                cache_manager.redis_client.setex(
                    cache_manager._get_cache_key(cache_type, cache_key),
                    ttl or cache_manager.ttl_settings.get(cache_type, 3600),
                    cache_manager._serialize_data(result)
                )
            
            logger.debug("Cache miss - result cached", function=func.__name__, cache_type=cache_type)
            return result
        
        return wrapper
    return decorator

# ============================================================================
# ASYNC CACHE SUPPORT
# ============================================================================

class AsyncRedisCacheManager(RedisCacheManager):
    """Async version of Redis cache manager"""
    
    def __init__(self, redis_url: str = None):
        super().__init__(redis_url)
        # Use async Redis client for async operations
        import aioredis
        self.async_redis = aioredis.from_url(self.redis_url, decode_responses=True)
    
    async def async_cache_market_data(self, symbol: str, data: Dict[str, Any], ttl: int = None) -> bool:
        """Async cache market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        ttl = ttl or self.ttl_settings['market_data']
        
        try:
            serialized_data = self._serialize_data(data)
            await self.async_redis.setex(cache_key, ttl, serialized_data)
            
            # Cache in sorted set
            timestamp = datetime.now().timestamp()
            await self.async_redis.zadd(f"{cache_key}:history", {serialized_data: timestamp})
            
            logger.debug("Market data cached async", symbol=symbol, ttl=ttl)
            return True
        except Exception as e:
            logger.error("Failed to cache market data async", symbol=symbol, error=str(e))
            return False
    
    async def async_get_market_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Async get market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        
        try:
            data = await self.async_redis.get(cache_key)
            if data:
                return self._deserialize_data(data)
            return None
        except Exception as e:
            logger.error("Failed to retrieve market data async", symbol=symbol, error=str(e))
            return None

# Global cache manager instance
cache_manager = RedisCacheManager() 
Redis Caching Strategy for Quantum Portfolio Optimization

This module implements a comprehensive caching strategy for:
- Real-time market data
- Quantum computation results
- User session management
- API response caching
- Portfolio optimization results
- Risk calculations
"""

import json
import pickle
import hashlib
from typing import Any, Dict, List, Optional, Union, Tuple
from datetime import datetime, timedelta
import redis
import structlog
from functools import wraps
import asyncio
from app.core.config import settings

logger = structlog.get_logger()

class RedisCacheManager:
    """
    Comprehensive Redis cache manager for quantum portfolio optimization
    """
    
    def __init__(self, redis_url: str = None):
        """Initialize Redis connection"""
        self.redis_url = redis_url or settings.REDIS_URL
        self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
        self.redis_binary = redis.from_url(self.redis_url, decode_responses=False)
        
        # Cache key prefixes for different data types
        self.prefixes = {
            'market_data': 'market:',
            'quantum_results': 'quantum:',
            'user_sessions': 'session:',
            'api_responses': 'api:',
            'portfolio_cache': 'portfolio:',
            'risk_calculations': 'risk:',
            'optimization_results': 'optimize:',
            'asset_data': 'asset:',
            'user_preferences': 'prefs:',
            'quantum_status': 'qstatus:'
        }
        
        # Cache TTL settings (in seconds)
        self.ttl_settings = {
            'market_data': 300,  # 5 minutes for real-time data
            'quantum_results': 3600,  # 1 hour for quantum computations
            'user_sessions': 86400,  # 24 hours for sessions
            'api_responses': 1800,  # 30 minutes for API responses
            'portfolio_cache': 600,  # 10 minutes for portfolio data
            'risk_calculations': 1800,  # 30 minutes for risk metrics
            'optimization_results': 7200,  # 2 hours for optimization results
            'asset_data': 3600,  # 1 hour for asset information
            'user_preferences': 86400,  # 24 hours for user preferences
            'quantum_status': 60  # 1 minute for quantum status
        }
        
        logger.info("Redis cache manager initialized", redis_url=self.redis_url)
    
    def _get_cache_key(self, prefix: str, identifier: str) -> str:
        """Generate cache key with prefix"""
        return f"{self.prefixes[prefix]}{identifier}"
    
    def _serialize_data(self, data: Any) -> str:
        """Serialize data for caching"""
        try:
            return json.dumps(data, default=str)
        except (TypeError, ValueError):
            # Fallback to pickle for complex objects
            return pickle.dumps(data).hex()
    
    def _deserialize_data(self, data: str, use_pickle: bool = False) -> Any:
        """Deserialize cached data"""
        try:
            if use_pickle:
                return pickle.loads(bytes.fromhex(data))
            return json.loads(data)
        except (json.JSONDecodeError, ValueError):
            # Try pickle if JSON fails
            try:
                return pickle.loads(bytes.fromhex(data))
            except:
                return None
    
    # ============================================================================
    # MARKET DATA CACHING
    # ============================================================================
    
    def cache_market_data(self, symbol: str, data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache real-time market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        ttl = ttl or self.ttl_settings['market_data']
        
        try:
            serialized_data = self._serialize_data(data)
            result = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Also cache in a sorted set for time-series data
            timestamp = datetime.now().timestamp()
            self.redis_client.zadd(f"{cache_key}:history", {serialized_data: timestamp})
            
            # Keep only last 1000 data points
            self.redis_client.zremrangebyrank(f"{cache_key}:history", 0, -1001)
            
            logger.debug("Market data cached", symbol=symbol, ttl=ttl)
            return result
        except Exception as e:
            logger.error("Failed to cache market data", symbol=symbol, error=str(e))
            return False
    
    def get_market_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                return self._deserialize_data(data)
            return None
        except Exception as e:
            logger.error("Failed to retrieve market data", symbol=symbol, error=str(e))
            return None
    
    def get_market_data_history(self, symbol: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get historical market data from cache"""
        cache_key = self._get_cache_key('market_data', f"{symbol}:history")
        
        try:
            # Get recent data points
            data_points = self.redis_client.zrevrange(cache_key, 0, limit - 1)
            return [self._deserialize_data(dp) for dp in data_points if dp]
        except Exception as e:
            logger.error("Failed to retrieve market data history", symbol=symbol, error=str(e))
            return []
    
    # ============================================================================
    # QUANTUM COMPUTATION CACHING
    # ============================================================================
    
    def cache_quantum_result(self, session_id: str, result: Dict[str, Any], ttl: int = None) -> bool:
        """Cache quantum computation results"""
        cache_key = self._get_cache_key('quantum_results', session_id)
        ttl = ttl or self.ttl_settings['quantum_results']
        
        try:
            # Add metadata
            result['cached_at'] = datetime.now().isoformat()
            result['ttl'] = ttl
            
            serialized_data = self._serialize_data(result)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Track quantum session in a set
            self.redis_client.sadd('quantum_sessions:active', session_id)
            
            logger.debug("Quantum result cached", session_id=session_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache quantum result", session_id=session_id, error=str(e))
            return False
    
    def get_quantum_result(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached quantum computation result"""
        cache_key = self._get_cache_key('quantum_results', session_id)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                result = self._deserialize_data(data)
                # Remove from active sessions if expired
                if not result:
                    self.redis_client.srem('quantum_sessions:active', session_id)
                return result
            return None
        except Exception as e:
            logger.error("Failed to retrieve quantum result", session_id=session_id, error=str(e))
            return None
    
    def cache_optimization_result(self, portfolio_id: str, algorithm: str, result: Dict[str, Any], ttl: int = None) -> bool:
        """Cache portfolio optimization results"""
        cache_key = self._get_cache_key('optimization_results', f"{portfolio_id}:{algorithm}")
        ttl = ttl or self.ttl_settings['optimization_results']
        
        try:
            result['cached_at'] = datetime.now().isoformat()
            result['algorithm'] = algorithm
            result['portfolio_id'] = portfolio_id
            
            serialized_data = self._serialize_data(result)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Track optimization runs
            self.redis_client.zadd('optimization_runs:recent', {portfolio_id: datetime.now().timestamp()})
            
            logger.debug("Optimization result cached", portfolio_id=portfolio_id, algorithm=algorithm)
            return success
        except Exception as e:
            logger.error("Failed to cache optimization result", portfolio_id=portfolio_id, error=str(e))
            return False
    
    # ============================================================================
    # USER SESSION MANAGEMENT
    # ============================================================================
    
    def cache_user_session(self, user_id: str, session_data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache user session data"""
        cache_key = self._get_cache_key('user_sessions', user_id)
        ttl = ttl or self.ttl_settings['user_sessions']
        
        try:
            session_data['last_activity'] = datetime.now().isoformat()
            session_data['expires_at'] = (datetime.now() + timedelta(seconds=ttl)).isoformat()
            
            serialized_data = self._serialize_data(session_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            # Track active users
            self.redis_client.zadd('users:active', {user_id: datetime.now().timestamp()})
            
            logger.debug("User session cached", user_id=user_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache user session", user_id=user_id, error=str(e))
            return False
    
    def get_user_session(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached user session"""
        cache_key = self._get_cache_key('user_sessions', user_id)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                session_data = self._deserialize_data(data)
                # Update last activity
                session_data['last_activity'] = datetime.now().isoformat()
                self.cache_user_session(user_id, session_data)
                return session_data
            return None
        except Exception as e:
            logger.error("Failed to retrieve user session", user_id=user_id, error=str(e))
            return None
    
    def invalidate_user_session(self, user_id: str) -> bool:
        """Invalidate user session"""
        cache_key = self._get_cache_key('user_sessions', user_id)
        
        try:
            self.redis_client.delete(cache_key)
            self.redis_client.zrem('users:active', user_id)
            logger.debug("User session invalidated", user_id=user_id)
            return True
        except Exception as e:
            logger.error("Failed to invalidate user session", user_id=user_id, error=str(e))
            return False
    
    # ============================================================================
    # API RESPONSE CACHING
    # ============================================================================
    
    def cache_api_response(self, endpoint: str, params: Dict[str, Any], response: Any, ttl: int = None) -> bool:
        """Cache API response"""
        # Create hash of endpoint and parameters
        cache_key_data = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        cache_hash = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_key = self._get_cache_key('api_responses', cache_hash)
        
        ttl = ttl or self.ttl_settings['api_responses']
        
        try:
            cache_data = {
                'endpoint': endpoint,
                'params': params,
                'response': response,
                'cached_at': datetime.now().isoformat(),
                'ttl': ttl
            }
            
            serialized_data = self._serialize_data(cache_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("API response cached", endpoint=endpoint, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache API response", endpoint=endpoint, error=str(e))
            return False
    
    def get_api_response(self, endpoint: str, params: Dict[str, Any]) -> Optional[Any]:
        """Retrieve cached API response"""
        cache_key_data = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        cache_hash = hashlib.md5(cache_key_data.encode()).hexdigest()
        cache_key = self._get_cache_key('api_responses', cache_hash)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                cache_data = self._deserialize_data(data)
                return cache_data.get('response')
            return None
        except Exception as e:
            logger.error("Failed to retrieve API response", endpoint=endpoint, error=str(e))
            return None
    
    # ============================================================================
    # PORTFOLIO AND RISK CACHING
    # ============================================================================
    
    def cache_portfolio_data(self, portfolio_id: str, data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache portfolio data"""
        cache_key = self._get_cache_key('portfolio_cache', portfolio_id)
        ttl = ttl or self.ttl_settings['portfolio_cache']
        
        try:
            data['cached_at'] = datetime.now().isoformat()
            serialized_data = self._serialize_data(data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("Portfolio data cached", portfolio_id=portfolio_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache portfolio data", portfolio_id=portfolio_id, error=str(e))
            return False
    
    def cache_risk_calculation(self, portfolio_id: str, risk_data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache risk calculation results"""
        cache_key = self._get_cache_key('risk_calculations', portfolio_id)
        ttl = ttl or self.ttl_settings['risk_calculations']
        
        try:
            risk_data['cached_at'] = datetime.now().isoformat()
            serialized_data = self._serialize_data(risk_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("Risk calculation cached", portfolio_id=portfolio_id, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache risk calculation", portfolio_id=portfolio_id, error=str(e))
            return False
    
    # ============================================================================
    # QUANTUM STATUS CACHING
    # ============================================================================
    
    def cache_quantum_status(self, backend_name: str, status_data: Dict[str, Any], ttl: int = None) -> bool:
        """Cache quantum computing status"""
        cache_key = self._get_cache_key('quantum_status', backend_name)
        ttl = ttl or self.ttl_settings['quantum_status']
        
        try:
            status_data['last_updated'] = datetime.now().isoformat()
            serialized_data = self._serialize_data(status_data)
            success = self.redis_client.setex(cache_key, ttl, serialized_data)
            
            logger.debug("Quantum status cached", backend=backend_name, ttl=ttl)
            return success
        except Exception as e:
            logger.error("Failed to cache quantum status", backend=backend_name, error=str(e))
            return False
    
    def get_quantum_status(self, backend_name: str) -> Optional[Dict[str, Any]]:
        """Get cached quantum status"""
        cache_key = self._get_cache_key('quantum_status', backend_name)
        
        try:
            data = self.redis_client.get(cache_key)
            if data:
                return self._deserialize_data(data)
            return None
        except Exception as e:
            logger.error("Failed to retrieve quantum status", backend=backend_name, error=str(e))
            return None
    
    # ============================================================================
    # CACHE MANAGEMENT AND UTILITIES
    # ============================================================================
    
    def clear_cache_by_pattern(self, pattern: str) -> int:
        """Clear cache entries matching a pattern"""
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                logger.info("Cache cleared by pattern", pattern=pattern, deleted_count=deleted)
                return deleted
            return 0
        except Exception as e:
            logger.error("Failed to clear cache by pattern", pattern=pattern, error=str(e))
            return 0
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            stats = {
                'total_keys': self.redis_client.dbsize(),
                'memory_usage': self.redis_client.info('memory'),
                'active_users': self.redis_client.zcard('users:active'),
                'active_quantum_sessions': self.redis_client.scard('quantum_sessions:active'),
                'recent_optimizations': self.redis_client.zcard('optimization_runs:recent')
            }
            return stats
        except Exception as e:
            logger.error("Failed to get cache stats", error=str(e))
            return {}
    
    def health_check(self) -> bool:
        """Check Redis connection health"""
        try:
            self.redis_client.ping()
            return True
        except Exception as e:
            logger.error("Redis health check failed", error=str(e))
            return False
    
    def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions and data"""
        try:
            # Remove expired user sessions
            expired_users = self.redis_client.zrangebyscore('users:active', 0, 
                                                          (datetime.now() - timedelta(hours=24)).timestamp())
            if expired_users:
                self.redis_client.zrem('users:active', *expired_users)
            
            # Remove old optimization runs (keep last 1000)
            optimization_count = self.redis_client.zcard('optimization_runs:recent')
            if optimization_count > 1000:
                self.redis_client.zremrangebyrank('optimization_runs:recent', 0, optimization_count - 1001)
            
            logger.info("Cache cleanup completed", expired_users=len(expired_users))
            return len(expired_users)
        except Exception as e:
            logger.error("Failed to cleanup expired sessions", error=str(e))
            return 0

# ============================================================================
# CACHE DECORATORS
# ============================================================================

def cache_result(cache_type: str, key_func=None, ttl: int = None):
    """
    Decorator for caching function results
    
    Args:
        cache_type: Type of cache ('api_responses', 'quantum_results', etc.)
        key_func: Function to generate cache key from function arguments
        ttl: Time to live in seconds
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get cache manager instance
            cache_manager = RedisCacheManager()
            
            # Generate cache key
            if key_func:
                cache_key = key_func(*args, **kwargs)
            else:
                # Default key generation
                key_parts = [func.__name__] + [str(arg) for arg in args] + [f"{k}:{v}" for k, v in sorted(kwargs.items())]
                cache_key = hashlib.md5(":".join(key_parts).encode()).hexdigest()
            
            # Try to get from cache
            if cache_type == 'api_responses':
                cached_result = cache_manager.get_api_response(func.__name__, kwargs)
            elif cache_type == 'quantum_results':
                cached_result = cache_manager.get_quantum_result(cache_key)
            else:
                cached_result = cache_manager.redis_client.get(cache_manager._get_cache_key(cache_type, cache_key))
                if cached_result:
                    cached_result = cache_manager._deserialize_data(cached_result)
            
            if cached_result is not None:
                logger.debug("Cache hit", function=func.__name__, cache_type=cache_type)
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            
            # Cache the result
            if cache_type == 'api_responses':
                cache_manager.cache_api_response(func.__name__, kwargs, result, ttl)
            elif cache_type == 'quantum_results':
                cache_manager.cache_quantum_result(cache_key, result, ttl)
            else:
                cache_manager.redis_client.setex(
                    cache_manager._get_cache_key(cache_type, cache_key),
                    ttl or cache_manager.ttl_settings.get(cache_type, 3600),
                    cache_manager._serialize_data(result)
                )
            
            logger.debug("Cache miss - result cached", function=func.__name__, cache_type=cache_type)
            return result
        
        return wrapper
    return decorator

# ============================================================================
# ASYNC CACHE SUPPORT
# ============================================================================

class AsyncRedisCacheManager(RedisCacheManager):
    """Async version of Redis cache manager"""
    
    def __init__(self, redis_url: str = None):
        super().__init__(redis_url)
        # Use async Redis client for async operations
        import aioredis
        self.async_redis = aioredis.from_url(self.redis_url, decode_responses=True)
    
    async def async_cache_market_data(self, symbol: str, data: Dict[str, Any], ttl: int = None) -> bool:
        """Async cache market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        ttl = ttl or self.ttl_settings['market_data']
        
        try:
            serialized_data = self._serialize_data(data)
            await self.async_redis.setex(cache_key, ttl, serialized_data)
            
            # Cache in sorted set
            timestamp = datetime.now().timestamp()
            await self.async_redis.zadd(f"{cache_key}:history", {serialized_data: timestamp})
            
            logger.debug("Market data cached async", symbol=symbol, ttl=ttl)
            return True
        except Exception as e:
            logger.error("Failed to cache market data async", symbol=symbol, error=str(e))
            return False
    
    async def async_get_market_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Async get market data"""
        cache_key = self._get_cache_key('market_data', symbol)
        
        try:
            data = await self.async_redis.get(cache_key)
            if data:
                return self._deserialize_data(data)
            return None
        except Exception as e:
            logger.error("Failed to retrieve market data async", symbol=symbol, error=str(e))
            return None

# Global cache manager instance
cache_manager = RedisCacheManager() 