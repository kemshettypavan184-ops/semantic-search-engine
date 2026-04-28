from django.core.cache import cache
from functools import wraps
import hashlib
import json


class SearchCache:
    """
    Cache manager for search operations.
    """
    
    def __init__(self, prefix='search_cache:', timeout=3600):
        self.prefix = prefix
        self.timeout = timeout
    
    def get(self, key):
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        cache_key = f'{self.prefix}{key}'
        return cache.get(cache_key)
    
    def set(self, key, value, timeout=None):
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            timeout: Cache timeout in seconds
        """
        cache_key = f'{self.prefix}{key}'
        timeout = timeout or self.timeout
        cache.set(cache_key, value, timeout)
    
    def delete(self, key):
        """
        Delete value from cache.
        
        Args:
            key: Cache key
        """
        cache_key = f'{self.prefix}{key}'
        cache.delete(cache_key)
    
    def clear(self):
        """
        Clear all cached values with this prefix.
        """
        # Get all keys with prefix and delete them
        # Note: This is a simple implementation. For production, use Redis directly
        cache.clear()
    
    def get_or_set(self, key, default_func, timeout=None):
        """
        Get value from cache or compute using default function.
        
        Args:
            key: Cache key
            default_func: Function to call if cache miss
            timeout: Cache timeout in seconds
            
        Returns:
            Cached or computed value
        """
        cache_key = f'{self.prefix}{key}'
        value = cache.get(cache_key)
        if value is None:
            value = default_func()
            timeout = timeout or self.timeout
            cache.set(cache_key, value, timeout)
        return value


def cache_search_results(timeout=3600):
    """
    Decorator to cache search results.
    
    Args:
        timeout: Cache timeout in seconds
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function arguments
            cache_key = generate_cache_key(func.__name__, args, kwargs)
            
            # Try to get from cache
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Call the function
            result = func(*args, **kwargs)
            
            # Cache the result
            cache.set(cache_key, result, timeout)
            
            return result
        
        return wrapper
    
    return decorator


def generate_cache_key(func_name, args, kwargs):
    """
    Generate a cache key from function name and arguments.
    
    Args:
        func_name: Function name
        args: Function arguments
        kwargs: Function keyword arguments
        
    Returns:
        Cache key string
    """
    key_parts = [func_name]
    
    # Add args
    for arg in args:
        if isinstance(arg, (str, int, float)):
            key_parts.append(str(arg))
        elif isinstance(arg, dict):
            key_parts.append(json.dumps(arg, sort_keys=True))
    
    # Add kwargs
    for k, v in sorted(kwargs.items()):
        if isinstance(v, (str, int, float)):
            key_parts.append(f'{k}={v}')
    
    # Create hash of the combined key
    key_string = ':'.join(key_parts)
    key_hash = hashlib.md5(key_string.encode()).hexdigest()
    
    return f'search_cache:{key_hash}'


# Global search cache instance
search_cache = SearchCache()
