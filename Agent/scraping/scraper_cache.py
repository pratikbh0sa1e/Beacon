"""
In-Memory Cache for Scraped Documents
Stores temporary embeddings and extracted text to avoid re-scraping
"""

import hashlib
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import numpy as np


@dataclass
class CachedDocument:
    """Represents a cached scraped document"""
    url: str
    raw_bytes: bytes
    extracted_text: str
    sections: List[Dict[str, str]]
    metadata: Dict[str, Any]
    timestamp: datetime
    embeddings: Optional[List[Dict[str, Any]]] = None
    
    def is_expired(self, ttl_minutes: int = 30) -> bool:
        """Check if cache entry has expired"""
        expiry_time = self.timestamp + timedelta(minutes=ttl_minutes)
        return datetime.now() > expiry_time


@dataclass
class CacheStats:
    """Cache statistics"""
    total_entries: int = 0
    total_size_mb: float = 0.0
    hits: int = 0
    misses: int = 0
    evictions: int = 0
    
    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return (self.hits / total * 100) if total > 0 else 0.0


class ScraperCache:
    """
    In-memory cache for scraped documents with TTL and size limits
    """
    
    def __init__(
        self,
        ttl_minutes: int = 30,
        max_size_mb: int = 500,
        max_entries: int = 100
    ):
        self.ttl_minutes = ttl_minutes
        self.max_size_mb = max_size_mb
        self.max_entries = max_entries
        
        # Cache storage
        self._cache: Dict[str, CachedDocument] = {}
        self._query_cache: Dict[str, List[str]] = {}  # query -> list of doc keys
        
        # Statistics
        self.stats = CacheStats()
    
    def _generate_key(self, url: str) -> str:
        """Generate cache key from URL"""
        return hashlib.md5(url.encode()).hexdigest()
    
    def _generate_query_key(self, query: str, source: str = "moe") -> str:
        """Generate cache key for query"""
        normalized = f"{source}:{query.lower().strip()}"
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def _get_cache_size_mb(self) -> float:
        """Calculate total cache size in MB"""
        total_bytes = sum(
            len(doc.raw_bytes) + len(doc.extracted_text.encode())
            for doc in self._cache.values()
        )
        return total_bytes / (1024 * 1024)
    
    def _evict_oldest(self):
        """Evict oldest cache entry"""
        if not self._cache:
            return
        
        oldest_key = min(
            self._cache.keys(),
            key=lambda k: self._cache[k].timestamp
        )
        del self._cache[oldest_key]
        self.stats.evictions += 1
    
    def _cleanup_expired(self):
        """Remove expired entries"""
        expired_keys = [
            key for key, doc in self._cache.items()
            if doc.is_expired(self.ttl_minutes)
        ]
        
        for key in expired_keys:
            del self._cache[key]
            self.stats.evictions += 1
    
    def _enforce_limits(self):
        """Enforce size and entry limits"""
        # Remove expired first
        self._cleanup_expired()
        
        # Enforce entry limit
        while len(self._cache) > self.max_entries:
            self._evict_oldest()
        
        # Enforce size limit
        while self._get_cache_size_mb() > self.max_size_mb and self._cache:
            self._evict_oldest()
    
    def put(
        self,
        url: str,
        raw_bytes: bytes,
        extracted_text: str,
        sections: List[Dict[str, str]],
        metadata: Dict[str, Any],
        embeddings: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """
        Store document in cache
        
        Returns:
            cache_key: str
        """
        key = self._generate_key(url)
        
        doc = CachedDocument(
            url=url,
            raw_bytes=raw_bytes,
            extracted_text=extracted_text,
            sections=sections,
            metadata=metadata,
            timestamp=datetime.now(),
            embeddings=embeddings
        )
        
        self._cache[key] = doc
        self._enforce_limits()
        
        # Update stats
        self.stats.total_entries = len(self._cache)
        self.stats.total_size_mb = self._get_cache_size_mb()
        
        return key
    
    def get(self, url: str) -> Optional[CachedDocument]:
        """Retrieve document from cache"""
        key = self._generate_key(url)
        doc = self._cache.get(key)
        
        if doc:
            if doc.is_expired(self.ttl_minutes):
                del self._cache[key]
                self.stats.misses += 1
                return None
            self.stats.hits += 1
            return doc
        
        self.stats.misses += 1
        return None
    
    def put_query_results(self, query: str, urls: List[str], source: str = "moe"):
        """Cache query results (list of URLs)"""
        query_key = self._generate_query_key(query, source)
        doc_keys = [self._generate_key(url) for url in urls]
        self._query_cache[query_key] = doc_keys
    
    def get_query_results(self, query: str, source: str = "moe") -> Optional[List[CachedDocument]]:
        """Retrieve cached query results"""
        query_key = self._generate_query_key(query, source)
        doc_keys = self._query_cache.get(query_key)
        
        if not doc_keys:
            return None
        
        # Get all documents
        docs = []
        for key in doc_keys:
            if key in self._cache:
                doc = self._cache[key]
                if not doc.is_expired(self.ttl_minutes):
                    docs.append(doc)
        
        # If any document is missing or expired, invalidate cache
        if len(docs) != len(doc_keys):
            del self._query_cache[query_key]
            return None
        
        return docs
    
    def add_embeddings(self, url: str, embeddings: List[Dict[str, Any]]):
        """Add embeddings to cached document"""
        key = self._generate_key(url)
        if key in self._cache:
            self._cache[key].embeddings = embeddings
    
    def clear(self):
        """Clear all cache"""
        self._cache.clear()
        self._query_cache.clear()
        self.stats = CacheStats()
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        self._cleanup_expired()
        return {
            "total_entries": len(self._cache),
            "total_size_mb": round(self._get_cache_size_mb(), 2),
            "max_size_mb": self.max_size_mb,
            "max_entries": self.max_entries,
            "ttl_minutes": self.ttl_minutes,
            "hits": self.stats.hits,
            "misses": self.stats.misses,
            "hit_rate": round(self.stats.hit_rate, 2),
            "evictions": self.stats.evictions
        }
    
    def list_cached_urls(self) -> List[Dict[str, Any]]:
        """List all cached URLs with metadata"""
        self._cleanup_expired()
        return [
            {
                "url": doc.url,
                "timestamp": doc.timestamp.isoformat(),
                "size_kb": len(doc.raw_bytes) / 1024,
                "has_embeddings": doc.embeddings is not None,
                "sections_count": len(doc.sections),
                "expires_in_minutes": int(
                    (doc.timestamp + timedelta(minutes=self.ttl_minutes) - datetime.now()).total_seconds() / 60
                )
            }
            for doc in self._cache.values()
        ]


# Global cache instance
scraper_cache = ScraperCache(
    ttl_minutes=30,
    max_size_mb=500,
    max_entries=100
)
