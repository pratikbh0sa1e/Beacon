"""
Web scraper for government policy documents
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
import logging
from urllib.parse import urljoin, urlparse, parse_qs
import os
import time
from datetime import datetime

from .keyword_filter import KeywordFilter
from .retry_utils import retry_with_backoff, RetriableError
from .content_fingerprint import canonicalize_url

logger = logging.getLogger(__name__)


class WebScraper:
    """Scrape government websites for policy documents"""
    
    def __init__(self, user_agent: str = None):
        """
        Initialize web scraper
        
        Args:
            user_agent: Custom user agent string
        """
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def scrape_page(self, url: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Scrape a single page
        
        Args:
            url: URL to scrape
            timeout: Request timeout in seconds
        
        Returns:
            Dict with page content and metadata
        """
        try:
            logger.info(f"Scraping: {url}")
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            return {
                "status": "success",
                "url": url,
                "title": soup.title.string if soup.title else "No title",
                "content": soup.get_text(strip=True),
                "html": str(soup),
                "scraped_at": datetime.utcnow().isoformat(),
                "status_code": response.status_code
            }
        
        except requests.exceptions.Timeout:
            logger.error(f"Timeout scraping {url}")
            return {
                "status": "error",
                "url": url,
                "error": "Request timeout",
                "scraped_at": datetime.utcnow().isoformat()
            }
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            return {
                "status": "error",
                "url": url,
                "error": str(e),
                "scraped_at": datetime.utcnow().isoformat()
            }
    
    def find_document_links(self, url: str, 
                           extensions: List[str] = None,
                           keywords: List[str] = None) -> List[Dict[str, str]]:
        """
        Find document links on a page with optional keyword filtering
        
        Args:
            url: Page URL to search
            extensions: File extensions to look for (default: pdf, docx, doc, pptx)
            keywords: Keywords to filter links (e.g., 'policy', 'circular')
        
        Returns:
            List of document links with metadata (only matching documents if keywords provided)
        """
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            return self.extract_document_links_from_soup(
                soup=soup,
                url=url,
                extensions=extensions,
                keywords=keywords
            )
        except Exception as e:
            logger.error(f"Error finding documents on {url}: {str(e)}")
            return []

    def extract_document_links_from_soup(
        self,
        soup: BeautifulSoup,
        url: str,
        extensions: List[str] = None,
        keywords: List[str] = None,
        verify_headers: bool = False
    ) -> List[Dict[str, str]]:
        """
        Extract document links from an already-parsed BeautifulSoup object.
        Reusing soup avoids double HTTP fetches during pagination.
        Handles query-string PDFs (file.pdf?download=1), query param wrappers
        (download.php?file=doc.pdf), fragments, <iframe>/<embed>/<object>,
        data-pdf/data-href attributes, and type="application/pdf" links.
        """
        if extensions is None:
            extensions = ['.pdf', '.docx', '.doc', '.pptx', '.xlsx', '.xls']
        normalized_exts = [ext.lower() for ext in extensions]

        keyword_filter = KeywordFilter(keywords)
        documents = []
        seen_urls = set()
        total_discovered = 0
        filtered_out = 0

        # Collect candidate (raw_href, label, mime_hint, download_hint) tuples
        candidates = []

        for link in soup.find_all('a', href=True):
            href = (link.get('href') or '').strip()
            if not href:
                continue
            label = (
                link.get_text(" ", strip=True)
                or link.get('title', '').strip()
                or link.get('aria-label', '').strip()
            )
            mime_hint = (link.get('type') or '').lower()
            download_hint = (link.get('download') or '') if isinstance(link.get('download'), str) else ''
            candidates.append((href, label, mime_hint, download_hint))

        for tag in soup.find_all(['iframe', 'embed'], src=True):
            src = (tag.get('src') or '').strip()
            if src:
                label = (tag.get('title') or '').strip()
                mime_hint = (tag.get('type') or '').lower()
                candidates.append((src, label, mime_hint, ''))

        for tag in soup.find_all('object', data=True):
            data_url = (tag.get('data') or '').strip()
            if data_url:
                label = (tag.get('title') or '').strip()
                mime_hint = (tag.get('type') or '').lower()
                candidates.append((data_url, label, mime_hint, ''))

        for attr in ('data-pdf', 'data-document-url'):
            for tag in soup.find_all(attrs={attr: True}):
                raw = (tag.get(attr) or '').strip()
                if raw:
                    label = (
                        tag.get_text(" ", strip=True)
                        or tag.get('title', '').strip()
                    )
                    candidates.append((raw, label, 'application/pdf' if attr == 'data-pdf' else '', ''))

        for href, link_text, mime_hint, download_hint in candidates:
            lower_href = href.lower()
            if lower_href.startswith(('#', 'javascript:', 'mailto:', 'tel:', 'data:')):
                continue

            absolute_url = urljoin(url, href)
            parsed = urlparse(absolute_url)
            if parsed.scheme not in ('http', 'https'):
                continue

            if not self._is_document_url(absolute_url, normalized_exts, mime_hint, download_hint):
                continue

            if verify_headers:
                header_info = self.verify_document_url_headers(absolute_url)
                if not header_info.get("is_document"):
                    logger.debug(f"Skipping non-document after header check: {absolute_url} ({header_info.get('content_type')})")
                    continue

            canon_url = canonicalize_url(absolute_url)
            if canon_url in seen_urls:
                continue
            seen_urls.add(canon_url)

            total_discovered += 1

            if not link_text:
                link_text = os.path.basename(parsed.path) or parsed.netloc

            match_result = self._evaluate_document_match(link_text, keyword_filter)
            if match_result['matches']:
                documents.append({
                    "url": absolute_url,
                    "text": link_text,
                    "type": self._get_file_extension(absolute_url, mime_hint, download_hint),
                    "source_page": url,
                    "found_at": datetime.utcnow().isoformat(),
                    "matched_keywords": match_result['matched_keywords']
                })
                logger.debug(f"Document matched: {link_text[:50]}... (keywords: {match_result['matched_keywords']})")
            else:
                filtered_out += 1
                logger.debug(f"Document filtered out: {link_text[:50]}...")

        if keyword_filter.is_active():
            logger.info(f"Found {len(documents)} matching documents out of {total_discovered} discovered on {url} (filtered out: {filtered_out})")
        else:
            logger.info(f"Found {len(documents)} documents on {url} (no filtering)")

        return documents
    
    def scrape_documents_section(self, url: str,
                                section_selector: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Scrape documents from a specific section of a page
        
        Args:
            url: Page URL
            section_selector: CSS selector for the documents section
        
        Returns:
            List of document links
        """
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find section if selector provided
            if section_selector:
                section = soup.select_one(section_selector)
                if not section:
                    logger.warning(f"Section '{section_selector}' not found on {url}")
                    return []
                soup = section
            
            documents = []
            
            # Find all document links
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(url, href)
                
                # Check if it's a document
                if self._is_document_url(absolute_url):
                    documents.append({
                        "url": absolute_url,
                        "title": link.get_text(strip=True),
                        "type": self._get_file_extension(absolute_url),
                        "source_page": url,
                        "found_at": datetime.utcnow().isoformat()
                    })
            
            return documents
        
        except Exception as e:
            logger.error(f"Error scraping documents section: {str(e)}")
            return []
    
    def scrape_with_pagination(self, base_url: str,
                              page_param: str = "page",
                              max_pages: int = 10) -> List[Dict[str, str]]:
        """
        Scrape documents from paginated pages
        
        Args:
            base_url: Base URL (e.g., https://example.com/documents)
            page_param: Query parameter for pagination
            max_pages: Maximum pages to scrape
        
        Returns:
            List of all documents found
        """
        all_documents = []
        
        for page_num in range(1, max_pages + 1):
            # Build paginated URL
            if '?' in base_url:
                page_url = f"{base_url}&{page_param}={page_num}"
            else:
                page_url = f"{base_url}?{page_param}={page_num}"
            
            logger.info(f"Scraping page {page_num}: {page_url}")
            
            documents = self.find_document_links(page_url)
            
            if not documents:
                logger.info(f"No documents found on page {page_num}, stopping pagination")
                break
            
            all_documents.extend(documents)
            
            # Be polite - wait between requests
            time.sleep(1)
        
        logger.info(f"Total documents found across {page_num} pages: {len(all_documents)}")
        return all_documents
    
    def _evaluate_document_match(self, link_text: str, keyword_filter: KeywordFilter) -> Dict[str, Any]:
        """
        Evaluate if a document link matches keyword criteria
        
        Args:
            link_text: The text of the document link
            keyword_filter: KeywordFilter instance to use for matching
        
        Returns:
            Dict with 'matches' (bool) and 'matched_keywords' (List[str])
        """
        return keyword_filter.evaluate(link_text)
    
    def verify_document_url_headers(self, url: str, timeout: int = 10) -> Dict[str, Any]:
        """Verify whether a URL serves a document via HTTP Content-Type / Content-Disposition.

        Uses HEAD first and falls back to streaming GET (immediately closed) if the
        server returns 405 Method Not Allowed or 403 Forbidden.
        """
        doc_mimes = (
            'application/pdf',
            'application/msword',
            'application/vnd.openxmlformats-officedocument',
            'application/vnd.ms-',
        )
        doc_exts = ('.pdf', '.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls')

        try:
            resp = self.session.head(url, timeout=timeout, allow_redirects=True)
            if resp.status_code in (405, 403, 501):
                resp = self.session.get(url, timeout=timeout, stream=True, allow_redirects=True)
                resp.close()

            if resp.status_code >= 400:
                return {"is_document": False, "status_code": resp.status_code, "content_type": "", "filename": None}

            content_type = (resp.headers.get("Content-Type") or "").lower()
            content_disp = resp.headers.get("Content-Disposition") or ""
            content_disp_lower = content_disp.lower()

            is_doc = (
                any(m in content_type for m in doc_mimes)
                or any(ext in content_disp_lower for ext in doc_exts)
            )
            return {
                "is_document": is_doc,
                "status_code": resp.status_code,
                "content_type": content_type,
                "content_disposition": content_disp,
            }
        except requests.RequestException as e:
            logger.debug(f"Header verification failed for {url}: {e}")
            return {"is_document": False, "error": str(e), "content_type": "", "content_disposition": ""}

    def _is_document_url(
        self,
        url: str,
        extensions: Optional[List[str]] = None,
        mime_hint: str = "",
        download_hint: str = ""
    ) -> bool:
        """Check if URL (path, query params, MIME type, or download attr) points to a document."""
        doc_extensions = extensions or ['.pdf', '.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls']
        parsed = urlparse(url)
        path = parsed.path.lower()

        # 1. Check URL path (ignores query string & fragment like .pdf?download=1#page=2)
        if any(path.endswith(ext) for ext in doc_extensions):
            return True

        # 2. Check query parameter values (e.g. download.php?file=notice.pdf)
        query_params = parse_qs(parsed.query)
        for values in query_params.values():
            for val in values:
                val_lower = val.lower()
                if any(val_lower.endswith(ext) for ext in doc_extensions):
                    return True

        # 3. Check HTML type / download hints
        if mime_hint:
            doc_mimes = (
                'application/pdf',
                'application/msword',
                'application/vnd.openxmlformats-officedocument',
                'application/vnd.ms-',
            )
            if any(m in mime_hint.lower() for m in doc_mimes):
                return True

        if download_hint:
            dl_lower = download_hint.lower()
            if any(dl_lower.endswith(ext) for ext in doc_extensions):
                return True

        return False

    def _get_file_extension(self, url: str, mime_hint: str = "", download_hint: str = "") -> str:
        """Extract file extension from URL path, query params, download attr, or MIME type."""
        parsed = urlparse(url)
        candidates = [parsed.path.lower()]
        for values in parse_qs(parsed.query).values():
            candidates.extend(v.lower() for v in values)
        if download_hint:
            candidates.append(download_hint.lower())

        for target in candidates:
            if target.endswith('.pdf'):
                return 'pdf'
            elif target.endswith('.docx') or target.endswith('.doc'):
                return 'docx'
            elif target.endswith('.pptx') or target.endswith('.ppt'):
                return 'pptx'
            elif target.endswith('.xlsx') or target.endswith('.xls'):
                return 'xlsx'

        if 'pdf' in (mime_hint or '').lower():
            return 'pdf'
        return 'unknown'
    
    def get_page_metadata(self, url: str) -> Dict[str, Any]:
        """
        Extract metadata from a page
        
        Args:
            url: Page URL
        
        Returns:
            Dict with page metadata
        """
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            metadata = {
                "url": url,
                "title": soup.title.string if soup.title else None,
                "description": None,
                "keywords": None,
                "author": None,
                "published_date": None
            }
            
            # Extract meta tags
            for meta in soup.find_all('meta'):
                name = meta.get('name', '').lower()
                property_attr = meta.get('property', '').lower()
                content = meta.get('content')
                
                if name == 'description' or property_attr == 'og:description':
                    metadata['description'] = content
                elif name == 'keywords':
                    metadata['keywords'] = content
                elif name == 'author':
                    metadata['author'] = content
                elif property_attr == 'article:published_time':
                    metadata['published_date'] = content
            
            return metadata
        
        except Exception as e:
            logger.error(f"Error extracting metadata from {url}: {str(e)}")
            return {"url": url, "error": str(e)}
    
    def detect_pagination_links(self, soup: BeautifulSoup) -> List[str]:
        """
        Detect pagination links on current page
        
        Args:
            soup: BeautifulSoup object of the page
        
        Returns:
            List of pagination link URLs
        """
        pagination_links = []
        
        # Common pagination selectors
        pagination_selectors = [
            '.pagination a',
            '.pager a',
            '.page-numbers a',
            '[class*="pagination"] a',
            'a[rel="next"]',
            'a[rel="prev"]'
        ]
        
        for selector in pagination_selectors:
            links = soup.select(selector)
            for link in links:
                href = link.get('href')
                if href:
                    pagination_links.append(href)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_links = []
        for link in pagination_links:
            if link not in seen:
                seen.add(link)
                unique_links.append(link)
        
        logger.debug(f"Detected {len(unique_links)} pagination links")
        return unique_links
    
    def extract_total_pages(self, soup: BeautifulSoup) -> Optional[int]:
        """
        Try to extract total page count from pagination
        
        Args:
            soup: BeautifulSoup object of the page
        
        Returns:
            Total number of pages or None if not detectable
        """
        # Look for pagination elements
        pagination_selectors = [
            '.pagination', '#pagination',
            '.pager', '.page-numbers',
            '[class*="pagination"]'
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
                    total = max(page_numbers)
                    logger.debug(f"Extracted total pages: {total}")
                    return total
        
        return None
    
    def scrape_with_retry(self, url: str, max_retries: int = 3) -> Dict[str, Any]:
        """
        Scrape with automatic retry and exponential backoff
        
        Args:
            url: URL to scrape
            max_retries: Maximum number of retry attempts
        
        Returns:
            Scraping result
        """
        def _scrape():
            try:
                result = self.scrape_page(url)
                
                # Check if result indicates an error
                if result.get('status') == 'error':
                    raise RetriableError(result.get('error', 'Unknown error'))
                
                return result
            
            except requests.exceptions.RequestException as e:
                raise RetriableError(str(e))
        
        try:
            return retry_with_backoff(_scrape, max_retries=max_retries)
        except Exception as e:
            logger.error(f"Failed to scrape {url} after {max_retries} retries: {str(e)}")
            return {
                "status": "error",
                "url": url,
                "error": f"Failed after {max_retries} retries: {str(e)}",
                "scraped_at": datetime.utcnow().isoformat()
            }
    
    def validate_document_content(self, document: Dict[str, str]) -> bool:
        """
        Validate that document content is not empty
        
        Args:
            document: Document dictionary
        
        Returns:
            True if document has valid content
        """
        # Check if document has required fields
        if not document.get('url'):
            logger.warning("Document missing URL")
            return False
        
        # Check if document has meaningful text
        text = document.get('text', '').strip()
        if not text or len(text) < 3:
            logger.warning(f"Document has empty or minimal content: {document.get('url')}")
            return False
        
        # Check if text is only whitespace
        if text.isspace():
            logger.warning(f"Document contains only whitespace: {document.get('url')}")
            return False
        
        return True
    
    def find_document_links_with_validation(self,
                                           url: str,
                                           extensions: List[str] = None,
                                           keywords: List[str] = None) -> List[Dict[str, str]]:
        """
        Find document links with content validation
        
        Args:
            url: Page URL to search
            extensions: File extensions to look for
            keywords: Keywords to filter links
        
        Returns:
            List of validated document links
        """
        documents = self.find_document_links(url, extensions, keywords)
        
        # Validate documents
        valid_documents = []
        for doc in documents:
            if self.validate_document_content(doc):
                valid_documents.append(doc)
            else:
                logger.debug(f"Filtered out invalid document: {doc.get('url')}")
        
        logger.info(f"Validated {len(valid_documents)}/{len(documents)} documents")
        
        return valid_documents
