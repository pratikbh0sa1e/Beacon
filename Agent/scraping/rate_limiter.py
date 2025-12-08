"""
Rate Limiter for Real-Time Scraping
Prevents abuse and ensures fair usage across users
"""

import time
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, Optional


class RateLimiter:
    """
    Rate limiter with both global and per-user limits
    """
    
    def __init__(
        self,
        max_requests_per_minute: int = 10,
        max_requests_per_user_per_hour: int = 30,
        max_requests_per_user_per_day: int = 100
    ):
        self.max_requests_per_minute = max_requests_per_minute
        self.max_requests_per_user_per_hour = max_requests_per_user_per_hour
        self.max_requests_per_user_per_day = max_requests_per_user_per_day
        
        # Global tracking
        self.global_requests: list = []
        
        # Per-user tracking
        self.user_requests: Dict[int, list] = defaultdict(list)
        
    def _cleanup_old_requests(self):
        """Remove requests older than 24 hours"""
        now = datetime.now()
        cutoff = now - timedelta(days=1)
        
        # Clean global
        self.global_requests = [
            req_time for req_time in self.global_requests 
            if req_time > cutoff
        ]
        
        # Clean per-user
        for user_id in list(self.user_requests.keys()):
            self.user_requests[user_id] = [
                req_time for req_time in self.user_requests[user_id]
                if req_time > cutoff
            ]
            if not self.user_requests[user_id]:
                del self.user_requests[user_id]
    
    def check_rate_limit(self, user_id: int) -> tuple[bool, Optional[str]]:
        """
        Check if request is allowed
        
        Returns:
            (allowed: bool, reason: Optional[str])
        """
        self._cleanup_old_requests()
        now = datetime.now()
        
        # Check global rate (per minute)
        one_minute_ago = now - timedelta(minutes=1)
        recent_global = [
            req for req in self.global_requests 
            if req > one_minute_ago
        ]
        
        if len(recent_global) >= self.max_requests_per_minute:
            return False, f"Global rate limit exceeded. Max {self.max_requests_per_minute} requests/minute."
        
        # Check per-user hourly rate
        one_hour_ago = now - timedelta(hours=1)
        user_recent_hour = [
            req for req in self.user_requests[user_id]
            if req > one_hour_ago
        ]
        
        if len(user_recent_hour) >= self.max_requests_per_user_per_hour:
            return False, f"User rate limit exceeded. Max {self.max_requests_per_user_per_hour} requests/hour."
        
        # Check per-user daily rate
        one_day_ago = now - timedelta(days=1)
        user_recent_day = [
            req for req in self.user_requests[user_id]
            if req > one_day_ago
        ]
        
        if len(user_recent_day) >= self.max_requests_per_user_per_day:
            return False, f"Daily limit exceeded. Max {self.max_requests_per_user_per_day} requests/day."
        
        return True, None
    
    def record_request(self, user_id: int):
        """Record a successful request"""
        now = datetime.now()
        self.global_requests.append(now)
        self.user_requests[user_id].append(now)
    
    def get_user_stats(self, user_id: int) -> dict:
        """Get usage statistics for a user"""
        self._cleanup_old_requests()
        now = datetime.now()
        
        one_hour_ago = now - timedelta(hours=1)
        one_day_ago = now - timedelta(days=1)
        
        user_reqs = self.user_requests.get(user_id, [])
        
        hourly_count = len([req for req in user_reqs if req > one_hour_ago])
        daily_count = len([req for req in user_reqs if req > one_day_ago])
        
        return {
            "requests_last_hour": hourly_count,
            "requests_last_day": daily_count,
            "hourly_limit": self.max_requests_per_user_per_hour,
            "daily_limit": self.max_requests_per_user_per_day,
            "hourly_remaining": max(0, self.max_requests_per_user_per_hour - hourly_count),
            "daily_remaining": max(0, self.max_requests_per_user_per_day - daily_count)
        }


# Global rate limiter instance
rate_limiter = RateLimiter(
    max_requests_per_minute=10,
    max_requests_per_user_per_hour=30,
    max_requests_per_user_per_day=100
)
