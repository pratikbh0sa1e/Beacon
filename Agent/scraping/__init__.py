"""
Real-Time Government Document Scraping Module
Handles on-demand scraping of government websites (MoE, etc.)
with in-memory caching and lazy embedding support.
"""

from .moe_scraper import MoEScraper
from .pdf_processor import PDFProcessor
from .scraper_cache import ScraperCache
from .rate_limiter import RateLimiter

__all__ = [
    'MoEScraper',
    'PDFProcessor',
    'ScraperCache',
    'RateLimiter'
]
