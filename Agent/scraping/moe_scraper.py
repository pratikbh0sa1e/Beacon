"""
Ministry of Education (MoE) Scraper
Scrapes PDF documents from MoE website based on queries
"""

import re
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin, urlparse


class MoEScraper:
    """
    Scraper for Ministry of Education India website
    """
    
    def __init__(self):
        self.base_urls = [
            "https://www.education.gov.in",
            "https://www.mhrd.gov.in"  # Old domain, redirects to education.gov.in
        ]
        
        # Common MoE pages with PDF listings
        self.search_pages = [
            "/en/documents",
            "/en/notifications",
            "/en/circulars",
            "/en/schemes-and-programmes",
            "/en/policies"
        ]
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _is_valid_pdf_url(self, url: str) -> bool:
        """Check if URL is a valid PDF link"""
        if not url:
            return False
        
        # Must end with .pdf
        if not url.lower().endswith('.pdf'):
            return False
        
        # Must be from MoE domain
        parsed = urlparse(url)
        valid_domains = ['education.gov.in', 'mhrd.gov.in']
        
        return any(domain in parsed.netloc for domain in valid_domains)
    
    def _extract_pdf_links(self, html: str, base_url: str) -> List[str]:
        """Extract all PDF links from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        pdf_links = []
        
        # Find all <a> tags
        for link in soup.find_all('a', href=True):
            href = link['href']
            
            # Convert relative URLs to absolute
            full_url = urljoin(base_url, href)
            
            if self._is_valid_pdf_url(full_url):
                pdf_links.append(full_url)
        
        return list(set(pdf_links))  # Remove duplicates
    
    def _search_page(self, page_url: str, query: str) -> List[str]:
        """Search a specific page for PDFs matching query"""
        try:
            response = self.session.get(page_url, timeout=15)
            response.raise_for_status()
            
            # Extract all PDF links
            pdf_links = self._extract_pdf_links(response.text, page_url)
            
            # Filter by query relevance
            if query:
                query_terms = query.lower().split()
                filtered_links = []
                
                for link in pdf_links:
                    link_lower = link.lower()
                    # Check if any query term is in the URL
                    if any(term in link_lower for term in query_terms):
                        filtered_links.append(link)
                
                return filtered_links
            
            return pdf_links
            
        except Exception as e:
            print(f"Error searching {page_url}: {e}")
            return []
    
    def _search_google(self, query: str, max_results: int = 10) -> List[str]:
        """
        Search Google for MoE PDFs (fallback method)
        Format: site:education.gov.in filetype:pdf {query}
        """
        try:
            # Construct Google search query
            search_query = f"site:education.gov.in filetype:pdf {query}"
            search_url = f"https://www.google.com/search?q={requests.utils.quote(search_query)}"
            
            response = self.session.get(search_url, timeout=15)
            response.raise_for_status()
            
            # Extract PDF links from search results
            pdf_links = self._extract_pdf_links(response.text, "https://www.google.com")
            
            # Filter to only MoE PDFs
            moe_pdfs = [link for link in pdf_links if self._is_valid_pdf_url(link)]
            
            return moe_pdfs[:max_results]
            
        except Exception as e:
            print(f"Google search failed: {e}")
            return []
    
    def scrape(
        self,
        query: str,
        max_pdfs: int = 10,
        use_google_fallback: bool = True
    ) -> Dict:
        """
        Scrape MoE website for PDFs matching query
        
        Args:
            query: Search query (e.g., "scholarship guidelines 2023")
            max_pdfs: Maximum number of PDFs to return
            use_google_fallback: Use Google search if direct scraping fails
        
        Returns:
            {
                "success": bool,
                "query": str,
                "pdf_urls": List[str],
                "total_found": int,
                "method": str,  # "direct" or "google"
                "timestamp": str,
                "error": Optional[str]
            }
        """
        start_time = datetime.now()
        all_pdf_urls = []
        
        # Method 1: Direct scraping of MoE pages
        for base_url in self.base_urls:
            for search_page in self.search_pages:
                page_url = base_url + search_page
                pdfs = self._search_page(page_url, query)
                all_pdf_urls.extend(pdfs)
                
                if len(all_pdf_urls) >= max_pdfs:
                    break
            
            if len(all_pdf_urls) >= max_pdfs:
                break
        
        # Remove duplicates
        all_pdf_urls = list(set(all_pdf_urls))
        method = "direct"
        
        # Method 2: Google search fallback
        if len(all_pdf_urls) < 3 and use_google_fallback:
            google_pdfs = self._search_google(query, max_pdfs)
            all_pdf_urls.extend(google_pdfs)
            all_pdf_urls = list(set(all_pdf_urls))
            method = "google" if google_pdfs else "direct"
        
        # Limit results
        all_pdf_urls = all_pdf_urls[:max_pdfs]
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        if not all_pdf_urls:
            return {
                "success": False,
                "query": query,
                "pdf_urls": [],
                "total_found": 0,
                "method": method,
                "timestamp": datetime.now().isoformat(),
                "processing_time": processing_time,
                "error": "No PDFs found matching query"
            }
        
        return {
            "success": True,
            "query": query,
            "pdf_urls": all_pdf_urls,
            "total_found": len(all_pdf_urls),
            "method": method,
            "timestamp": datetime.now().isoformat(),
            "processing_time": processing_time,
            "error": None
        }
    
    def get_document_info(self, pdf_url: str) -> Dict:
        """
        Get metadata about a PDF without downloading it
        
        Returns:
            {
                "url": str,
                "filename": str,
                "size_mb": float,
                "accessible": bool
            }
        """
        try:
            response = self.session.head(pdf_url, timeout=10, allow_redirects=True)
            
            filename = pdf_url.split('/')[-1]
            size_mb = 0
            
            if 'content-length' in response.headers:
                size_mb = int(response.headers['content-length']) / (1024 * 1024)
            
            return {
                "url": pdf_url,
                "filename": filename,
                "size_mb": round(size_mb, 2),
                "accessible": response.status_code == 200
            }
            
        except Exception as e:
            return {
                "url": pdf_url,
                "filename": pdf_url.split('/')[-1],
                "size_mb": 0,
                "accessible": False,
                "error": str(e)
            }


# Global scraper instance
moe_scraper = MoEScraper()
