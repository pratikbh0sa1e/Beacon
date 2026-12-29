"""Domain-cached robots.txt compliance checker using Python stdlib urllib.robotparser."""
import logging
import threading
import time
import urllib.robotparser
from typing import Dict, Tuple
from urllib.parse import urlparse

import requests

logger = logging.getLogger(__name__)

_DEFAULT_CACHE_TTL_SECONDS = 3600  # 1 hour
_DEFAULT_USER_AGENT = "BEACON-PolicyBot/2.0"


class RobotsChecker:
    """Thread-safe, TTL-cached robots.txt checker."""

    def __init__(self, user_agent: str = _DEFAULT_USER_AGENT, cache_ttl: int = _DEFAULT_CACHE_TTL_SECONDS, timeout: int = 5):
        self.user_agent = user_agent
        self.cache_ttl = cache_ttl
        self.timeout = timeout
        self._lock = threading.Lock()
        self._cache: Dict[str, Tuple[float, urllib.robotparser.RobotFileParser]] = {}

    def _get_parser(self, origin: str) -> urllib.robotparser.RobotFileParser:
        now = time.monotonic()
        with self._lock:
            cached = self._cache.get(origin)
            if cached and (now - cached[0]) < self.cache_ttl:
                return cached[1]

        rp = urllib.robotparser.RobotFileParser()
        robots_url = f"{origin}/robots.txt"
        try:
            resp = requests.get(
                robots_url,
                timeout=self.timeout,
                headers={"User-Agent": self.user_agent},
            )
            if resp.status_code == 200:
                rp.parse(resp.text.splitlines())
            else:
                # Missing/unavailable robots.txt defaults to allowed (RFC 9309)
                rp.allow_all = True
        except Exception as e:
            logger.debug(f"Could not fetch {robots_url}: {e} (defaulting to allow)")
            rp.allow_all = True

        with self._lock:
            self._cache[origin] = (now, rp)
        return rp

    def can_fetch(self, url: str) -> bool:
        """Return True if our user agent is permitted to fetch the given URL."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                return False
            origin = f"{parsed.scheme}://{parsed.netloc}"
            parser = self._get_parser(origin)
            return parser.can_fetch(self.user_agent, url)
        except Exception:
            return True
