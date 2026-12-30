"""
Pagination Engine for automatically detecting and following pagination links
"""
import logging
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse
import hashlib
import re
import time

from .config import ScrapingConfig
from .robots_checker import RobotsChecker
from .retry_utils import retry_with_backoff, RetriableError

logger = logging.getLogger(__name__)


class PaginationEngine:
    """Automatically detect and follow pagination links"""
    
    def __init__(self, scraper, respect_robots: bool = True):
        """
        Initialize pagination engine
        
        Args:
            scraper: WebScraper instance to use for fetching pages
            respect_robots: Respect site robots.txt directives (RFC 9309)
        """
        self.scraper = scraper
        self.respect_robots = respect_robots
        self.robots_checker = RobotsChecker() if respect_robots else None
    
    _DOC_EXTENSIONS = ('.pdf', '.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls')

    def _is_valid_pagination_url(self, candidate_url: str, base_url: str, raw_href: str = "") -> bool:
        """Ensure candidate pagination URL is http(s), same-origin, non-junk, and not a document."""
        if raw_href:
            lower_raw = raw_href.strip().lower()
            if not lower_raw or lower_raw.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
                return False

        parsed = urlparse(candidate_url)
        base_parsed = urlparse(base_url)

        if parsed.scheme not in ('http', 'https'):
            return False
        if parsed.netloc.lower() != base_parsed.netloc.lower():
            return False
        if parsed.path.lower().endswith(self._DOC_EXTENSIONS):
            return False
        return True

    def _is_disabled_link(self, tag) -> bool:
        """Return True if a link/parent looks disabled."""
        classes = ' '.join(tag.get('class', [])).lower()
        aria_disabled = (tag.get('aria-disabled') or '').lower()
        if 'disabled' in classes or aria_disabled == 'true' or tag.has_attr('disabled'):
            return True
        parent = tag.parent
        if parent and hasattr(parent, 'get'):
            p_classes = ' '.join(parent.get('class', [])).lower()
            if 'disabled' in p_classes:
                return True
        return False

    def detect_pagination(self, soup: BeautifulSoup, base_url: str) -> Optional[Dict[str, Any]]:
        """
        Detect pagination pattern on a page using a reliability hierarchy:
        1. Explicit HTML rel="next" (<link> or <a>)
        2. Query parameter pagination (?page=2, ?p=2, ?paged=2, etc.)
        3. Explicit path segment pagination (/page/2/, /p/2/, /pg/2/)
        4. Semantic next button/link (aria-label/class/text)
        """
        # Priority 1: Explicit rel="next" (<link> in <head> or <a> in <body>)
        rel_next = self._detect_rel_next(soup, base_url)
        if rel_next:
            logger.info(f"Detected rel=next pagination: {rel_next}")
            return rel_next

        # Priority 2: Query parameter pagination (?page=2, ?p=2, etc.)
        query_pattern = self._detect_query_param_pagination(soup, base_url)
        if query_pattern:
            logger.info(f"Detected query parameter pagination: {query_pattern}")
            return query_pattern

        # Priority 3: Explicit path segment pagination (/page/2/, /p/2/, /pg/2/)
        path_pattern = self._detect_path_pagination(soup, base_url)
        if path_pattern:
            logger.info(f"Detected path segment pagination: {path_pattern}")
            return path_pattern

        # Priority 4: Next button/link
        next_button = self._detect_next_button(soup, base_url)
        if next_button:
            logger.info(f"Detected next button pagination: {next_button}")
            return next_button

        logger.debug(f"No pagination detected on {base_url}")
        return None

    def _detect_rel_next(self, soup: BeautifulSoup, base_url: str) -> Optional[Dict[str, Any]]:
        """Detect explicit HTML5 rel='next' pagination link."""
        for tag in soup.find_all(['link', 'a'], href=True):
            rel = tag.get('rel') or []
            if isinstance(rel, str):
                rel = rel.split()
            if 'next' not in [r.lower() for r in rel]:
                continue
            if self._is_disabled_link(tag):
                continue
            raw_href = tag['href']
            next_url = urljoin(base_url, raw_href)
            if not self._is_valid_pagination_url(next_url, base_url, raw_href):
                continue
            return {
                'pattern': 'next_button',
                'next_url': next_url,
                'total_pages': self._extract_total_pages(soup),
                'base_url': base_url,
                'has_explicit_next': True,
            }
        return None

    def _detect_query_param_pagination(self, soup: BeautifulSoup, base_url: str) -> Optional[Dict[str, Any]]:
        """Detect query parameter based pagination (?page=2, ?paged=2, etc.) on same origin/path."""
        param_names = ['page', 'paged', 'p', 'pg', 'pagenum', 'pagenumber']
        base_parsed = urlparse(base_url)

        # Determine current page number from base_url if present
        base_qs = parse_qs(base_parsed.query)
        candidates = []

        for link in soup.find_all('a', href=True):
            if self._is_disabled_link(link):
                continue
            raw_href = link['href']
            absolute_url = urljoin(base_url, raw_href)
            if not self._is_valid_pagination_url(absolute_url, base_url, raw_href):
                continue

            parsed = urlparse(absolute_url)
            # Must point to the same listing path (avoids matching unrelated links)
            if parsed.path.rstrip('/') != base_parsed.path.rstrip('/'):
                continue

            query_params = parse_qs(parsed.query)
            for param_name in param_names:
                if param_name not in query_params:
                    continue
                try:
                    page_num = int(query_params[param_name][0])
                except (ValueError, IndexError):
                    continue
                current_page = 1
                if param_name in base_qs:
                    try:
                        current_page = int(base_qs[param_name][0])
                    except (ValueError, IndexError):
                        current_page = 1
                # Guard against absurd ID-like numbers unless sequentially next
                if page_num > current_page and page_num <= max(current_page + 20, 50):
                    candidates.append((page_num, param_name, absolute_url))

        if not candidates:
            return None

        # Prefer the smallest page_num strictly greater than current page
        candidates.sort(key=lambda item: item[0])
        next_page_num, param_name, next_url = candidates[0]
        return {
            'pattern': 'query_param',
            'param_name': param_name,
            'next_url': next_url,
            'next_page_num': next_page_num,
            'total_pages': self._extract_total_pages(soup),
            'base_url': base_url,
            'has_explicit_next': True,
        }

    def _detect_path_pagination(self, soup: BeautifulSoup, base_url: str) -> Optional[Dict[str, Any]]:
        """Detect explicit path segment pagination (/page/2/, /p/2/, /pg/2/) — avoids bare /2025/ false positives."""
        path_patterns = [
            r'/page/(\d+)/?$',
            r'/pg/(\d+)/?$',
            r'/p/(\d+)/?$',
        ]
        base_parsed = urlparse(base_url)

        # Determine current page number from base_url if present
        current_page = 1
        for pattern in path_patterns:
            m = re.search(pattern, base_parsed.path)
            if m:
                current_page = int(m.group(1))
                break

        candidates = []
        for link in soup.find_all('a', href=True):
            if self._is_disabled_link(link):
                continue
            raw_href = link['href']
            absolute_url = urljoin(base_url, raw_href)
            if not self._is_valid_pagination_url(absolute_url, base_url, raw_href):
                continue

            parsed = urlparse(absolute_url)
            for pattern in path_patterns:
                match = re.search(pattern, parsed.path)
                if match:
                    page_num = int(match.group(1))
                    if page_num > current_page and page_num <= max(current_page + 20, 50):
                        candidates.append((page_num, pattern, absolute_url))

        if not candidates:
            return None

        candidates.sort(key=lambda item: item[0])
        next_page_num, pattern, next_url = candidates[0]
        return {
            'pattern': 'path_segment',
            'path_pattern': pattern,
            'next_url': next_url,
            'next_page_num': next_page_num,
            'total_pages': self._extract_total_pages(soup),
            'base_url': base_url,
            'has_explicit_next': True,
        }

    def _detect_next_button(self, soup: BeautifulSoup, base_url: str) -> Optional[Dict[str, Any]]:
        """Detect semantic next button/link with strict matching and same-origin validation."""
        exact_text_indicators = {'next', 'next page', 'next »', '»', '›', '→', 'अगला', 'आगे'}
        word_pattern = re.compile(r'\b(next|next[-_\s]?page)\b', re.IGNORECASE)

        for link in soup.find_all('a', href=True):
            if self._is_disabled_link(link):
                continue
            raw_href = link['href']
            next_url = urljoin(base_url, raw_href)
            if not self._is_valid_pagination_url(next_url, base_url, raw_href):
                continue

            link_text = link.get_text(" ", strip=True).lower()
            link_aria = (link.get('aria-label') or '').lower()
            link_title = (link.get('title') or '').lower()
            link_class = ' '.join(link.get('class', [])).lower()
            link_id = (link.get('id') or '').lower()

            matched = (
                link_text in exact_text_indicators
                or bool(word_pattern.search(link_text))
                or bool(word_pattern.search(link_aria))
                or bool(word_pattern.search(link_title))
                or bool(word_pattern.search(link_class))
                or bool(word_pattern.search(link_id))
            )

            if matched:
                return {
                    'pattern': 'next_button',
                    'next_url': next_url,
                    'total_pages': self._extract_total_pages(soup),
                    'base_url': base_url,
                    'has_explicit_next': True,
                }

        return None
    
    def _extract_total_pages(self, soup: BeautifulSoup) -> Optional[int]:
        """Try to extract total page count from pagination"""
        # Look for pagination elements
        pagination_selectors = [
            '.pagination', '#pagination', 
            '.pager', '.page-numbers',
            '[class*="pagination"]', '[class*="pager"]'
        ]
        
        for selector in pagination_selectors:
            pagination = soup.select_one(selector)
            if pagination:
                # Find all page numbers
                page_numbers = []
                for link in pagination.find_all('a'):
                    text = link.get_text(strip=True)
                    if text.isdigit():
                        page_numbers.append(int(text))
                
                if page_numbers:
                    return max(page_numbers)
        
        return None
    
    def build_page_url(self, base_url: str, page_num: int, pattern_info: Dict[str, Any]) -> str:
        """
        Build URL for a specific page number
        
        Args:
            base_url: Base URL
            page_num: Page number to build URL for
            pattern_info: Pagination pattern info from detect_pagination
        
        Returns:
            URL for the specified page
        """
        pattern = pattern_info['pattern']
        
        if pattern == 'query_param':
            param_name = pattern_info['param_name']
            parsed = urlparse(base_url)
            query_params = parse_qs(parsed.query)
            query_params[param_name] = [str(page_num)]
            
            # Rebuild URL with new query params
            new_query = urlencode(query_params, doseq=True)
            new_url = urlunparse((
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                parsed.params,
                new_query,
                parsed.fragment
            ))
            return new_url
        
        elif pattern == 'path_segment':
            path_pattern = pattern_info.get('path_pattern', r'/page/(\d+)/?$')
            parsed = urlparse(base_url)

            if '/pg/' in path_pattern:
                token = 'pg'
            elif '/p/' in path_pattern:
                token = 'p'
            else:
                token = 'page'

            regex = rf'/{token}/\d+/?$'
            if re.search(regex, parsed.path):
                new_path = re.sub(regex, f'/{token}/{page_num}/', parsed.path)
            else:
                # Page 1 URL has no /page/1/ segment yet — append it
                base_path = parsed.path.rstrip('/')
                new_path = f'{base_path}/{token}/{page_num}/'

            return urlunparse((
                parsed.scheme,
                parsed.netloc,
                new_path,
                parsed.params,
                parsed.query,
                parsed.fragment
            ))
        
        elif pattern == 'next_button':
            # For next button, we need to follow the next_url
            return pattern_info.get('next_url', base_url)
        
        return base_url
    
    def scrape_all_pages(self, 
                        base_url: str,
                        keywords: Optional[List[str]] = None,
                        max_pages: int = 10,
                        delay: float = 1.0,
                        max_documents: Optional[int] = None) -> List[Dict[str, str]]:
        """
        Scrape all pages following pagination
        
        Args:
            base_url: Starting URL
            keywords: Keywords to filter documents
            max_pages: Maximum number of pages to scrape
            delay: Delay between page requests (seconds)
            max_documents: Maximum documents to collect (defaults to ScrapingConfig.MAX_DOCUMENTS_PER_SOURCE)
        
        Returns:
            List of all documents found across all pages (up to max_documents limit)
        """
        from Agent.web_scraping.content_fingerprint import canonicalize_url

        all_documents = []
        seen_doc_urls = set()
        seen_page_fingerprints = set()
        current_url = base_url
        pages_scraped = 0
        consecutive_no_new = 0
        visited_urls = set()
        
        # Use config default if not specified
        if max_documents is None:
            max_documents = ScrapingConfig.get_max_documents()
        
        logger.info(f"Starting pagination scraping from {base_url} (max {max_pages} pages, max {max_documents} documents)")
        
        while pages_scraped < max_pages and len(all_documents) < max_documents:
            canonical_current = canonicalize_url(current_url)
            if canonical_current in visited_urls:
                logger.info(f"Cycle detected at {current_url}, terminating pagination")
                break
            if self.robots_checker and not self.robots_checker.can_fetch(current_url):
                logger.warning(f"Blocked by robots.txt, skipping: {current_url}")
                break
            visited_urls.add(canonical_current)

            pages_scraped += 1
            logger.info(f"Scraping page {pages_scraped}: {current_url}")
            
            # Fetch page ONCE with retry/backoff on transient 429/5xx errors
            try:
                def _fetch():
                    resp = self.scraper.session.get(current_url, timeout=30)
                    if resp.status_code in (429, 500, 502, 503, 504):
                        retry_after = resp.headers.get("Retry-After") if hasattr(resp, "headers") else None
                        if retry_after and str(retry_after).isdigit():
                            time.sleep(min(int(retry_after), 10))
                        raise RetriableError(f"HTTP {resp.status_code} fetching {current_url}")
                    resp.raise_for_status()
                    return resp

                response = retry_with_backoff(_fetch, max_retries=3, base_delay=1.0)
                soup = BeautifulSoup(response.content, 'html.parser')
            except Exception as e:
                logger.error(f"Error fetching page {pages_scraped}: {str(e)}")
                break

            # Respect <link rel="canonical"> loop-back trap on pages > 1
            if pages_scraped > 1:
                canonical_tag = soup.find('link', rel=lambda v: v and 'canonical' in ([v] if isinstance(v, str) else v))
                if canonical_tag and canonical_tag.get('href'):
                    canon_href = canonicalize_url(urljoin(current_url, canonical_tag['href']))
                    if canon_href in visited_urls and canon_href != canonical_current:
                        logger.info(f"Canonical tag on page {pages_scraped} loops back to visited page {canon_href}; stopping")
                        break
            
            # Find documents on current page (avoid double HTTP fetch)
            if hasattr(self.scraper, "extract_document_links_from_soup"):
                documents = self.scraper.extract_document_links_from_soup(soup, current_url, keywords=keywords)
            else:
                documents = self.scraper.find_document_links(current_url, keywords=keywords)
            
            # Early termination if no documents found
            if not documents:
                logger.info(f"No documents found on page {pages_scraped}, terminating pagination early")
                break

            # Content fingerprint check: detect soft-404 / loop-back returning identical doc set
            page_doc_keys = sorted(canonicalize_url(d.get('url', '')) for d in documents if d.get('url'))
            page_fp = hashlib.sha256("|".join(page_doc_keys).encode("utf-8")).hexdigest()
            if page_fp in seen_page_fingerprints:
                logger.info(f"Page {pages_scraped} returned identical document set as an earlier page; stopping pagination")
                break
            seen_page_fingerprints.add(page_fp)
            
            # Deduplicate documents across pages (e.g. pinned/featured PDFs)
            new_documents = []
            for doc in documents:
                doc_canon = canonicalize_url(doc.get('url', ''))
                if not doc_canon or doc_canon in seen_doc_urls:
                    continue
                seen_doc_urls.add(doc_canon)
                new_documents.append(doc)

            if not new_documents:
                consecutive_no_new += 1
                logger.info(f"No new unique documents on page {pages_scraped} ({consecutive_no_new}/2)")
                if consecutive_no_new >= 2:
                    logger.info("Stopping pagination: repeated content / no new documents across 2 consecutive pages")
                    break
            else:
                consecutive_no_new = 0

            # Add documents but respect the limit
            remaining_capacity = max_documents - len(all_documents)
            documents_to_add = new_documents[:remaining_capacity]
            all_documents.extend(documents_to_add)
            
            logger.info(f"Found {len(documents)} documents ({len(new_documents)} new) on page {pages_scraped}, added {len(documents_to_add)} (total: {len(all_documents)}/{max_documents})")
            
            # Check if we've reached the document limit
            if len(all_documents) >= max_documents:
                logger.info(f"Reached maximum document limit ({max_documents}), stopping pagination")
                break
            
            # Detect pagination for next page
            pagination_info = self.detect_pagination(soup, current_url)
            
            if not pagination_info:
                logger.info(f"No more pagination detected after page {pages_scraped}")
                break
            
            # Prefer explicit next_url (preserves query filters & follows 1 2 3 4 5 ... Next past visible window)
            explicit_next = pagination_info.get('next_url')
            if explicit_next and canonicalize_url(explicit_next) not in visited_urls:
                current_url = explicit_next
            elif pagination_info['pattern'] == 'next_button':
                logger.info(f"No unvisited next page available after page {pages_scraped}")
                break
            else:
                # Fallback: check total_pages before synthesizing URL
                total_pages = pagination_info.get('total_pages')
                if total_pages and pages_scraped >= total_pages:
                    logger.info(f"Reached last page ({total_pages})")
                    break
                next_page_num = pages_scraped + 1
                next_url = self.build_page_url(base_url, next_page_num, pagination_info)
                if canonicalize_url(next_url) in visited_urls:
                    logger.info(f"Built pagination URL already visited ({next_url}), stopping")
                    break
                current_url = next_url
            
            # Be polite - wait between requests
            if pages_scraped < max_pages:
                time.sleep(delay)
        
        logger.info(f"Pagination complete: scraped {pages_scraped} pages, found {len(all_documents)} documents")
        
        return all_documents
    
    def extract_total_pages(self, soup: BeautifulSoup) -> Optional[int]:
        """
        Public method to extract total page count
        
        Args:
            soup: BeautifulSoup object of the page
        
        Returns:
            Total number of pages or None if not detectable
        """
        return self._extract_total_pages(soup)
