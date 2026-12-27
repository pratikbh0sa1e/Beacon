"""
PDF and document downloader for web scraping
"""
import requests
import os
from typing import Dict, Any, Optional
import logging
from datetime import datetime
import hashlib
from pathlib import Path

logger = logging.getLogger(__name__)


class PDFDownloader:
    """Download documents from URLs"""
    
    def __init__(self, download_dir: str = "temp_downloads"):
        """
        Initialize downloader
        
        Args:
            download_dir: Directory to store downloaded files
        """
        self.download_dir = download_dir
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BEACON Policy Intelligence Bot/1.0'
        })
        
        # Create download directory if it doesn't exist
        Path(self.download_dir).mkdir(parents=True, exist_ok=True)
    
    def download_document(self, url: str,
                         filename: Optional[str] = None,
                         timeout: int = 60,
                         retry_count: int = 3,
                         etag: Optional[str] = None,
                         last_modified: Optional[str] = None) -> Dict[str, Any]:
        """
        Download a document from URL with retry logic, conditional HTTP caching,
        SSRF protection, size caps, and PDF magic-byte validation.
        
        Args:
            url: Document URL
            filename: Custom filename (optional, will generate from URL if not provided)
            timeout: Download timeout in seconds
            retry_count: Number of retry attempts for failed downloads
            etag: Previous ETag header for If-None-Match conditional request
            last_modified: Previous Last-Modified header for If-Modified-Since request
        
        Returns:
            Dict with download status and file info (status='not_modified' on HTTP 304)
        """
        from backend.utils.url_validator import is_safe_url
        from Agent.web_scraping.content_fingerprint import is_valid_pdf_file

        is_safe, reason = is_safe_url(url)
        if not is_safe:
            logger.warning(f"Blocked unsafe download URL {url}: {reason}")
            return {
                "status": "error",
                "url": url,
                "error": f"Blocked unsafe URL: {reason}",
                "filepath": None,
            }

        max_bytes = int(os.getenv("MAX_DOWNLOAD_BYTES", str(50 * 1024 * 1024)))
        last_error = None
        
        for attempt in range(retry_count):
            filepath = None
            try:
                logger.info(f"Downloading: {url} (attempt {attempt + 1}/{retry_count})")
                
                # Generate or sanitize filename to prevent path traversal
                if not filename:
                    filename = self._generate_filename(url)
                safe_name = os.path.basename(self._sanitize_filename(filename))
                if not safe_name:
                    safe_name = self._generate_filename(url)
                
                base_dir = os.path.realpath(self.download_dir)
                filepath = os.path.realpath(os.path.join(base_dir, safe_name))
                if os.path.commonpath([base_dir, filepath]) != base_dir:
                    return {
                        "status": "error",
                        "url": url,
                        "error": "Invalid filename (path traversal detected)",
                        "filepath": None,
                    }
                filename = safe_name
                
                # Try different user agents on retry + conditional caching headers
                headers = {
                    'User-Agent': self._get_user_agent(attempt),
                    'Accept': 'application/pdf,application/octet-stream,*/*',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Referer': url.rsplit('/', 1)[0] + '/'
                }
                if etag:
                    headers['If-None-Match'] = etag
                if last_modified:
                    headers['If-Modified-Since'] = last_modified
                
                # Download file with size limit
                response = self.session.get(url, timeout=timeout, stream=True, headers=headers)
                if response.status_code == 304:
                    logger.info(f"Document unchanged (HTTP 304): {url}")
                    return {
                        "status": "not_modified",
                        "url": url,
                        "etag": response.headers.get("ETag", etag),
                        "last_modified": response.headers.get("Last-Modified", last_modified),
                    }
                response.raise_for_status()
                
                content_type = response.headers.get('Content-Type', '')
                content_length = response.headers.get('Content-Length')
                if content_length and content_length.isdigit() and int(content_length) > max_bytes:
                    return {
                        "status": "error",
                        "url": url,
                        "error": f"File exceeds max allowed size ({max_bytes} bytes)",
                        "filepath": None,
                    }
                
                bytes_written = 0
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            bytes_written += len(chunk)
                            if bytes_written > max_bytes:
                                f.close()
                                os.unlink(filepath)
                                return {
                                    "status": "error",
                                    "url": url,
                                    "error": f"File exceeded max allowed size ({max_bytes} bytes)",
                                    "filepath": None,
                                }
                            f.write(chunk)
                
                # Validate PDF magic header to reject HTML error/login pages disguised as PDFs
                if filename.lower().endswith('.pdf') or 'pdf' in content_type.lower():
                    pdf_ok, pdf_err = is_valid_pdf_file(filepath)
                    if not pdf_ok:
                        if os.path.exists(filepath):
                            os.unlink(filepath)
                        return {
                            "status": "error",
                            "url": url,
                            "error": pdf_err,
                            "filepath": None,
                        }
                
                # Get file size
                file_size = os.path.getsize(filepath)
                
                # Calculate file hash for deduplication
                file_hash = self._calculate_file_hash(filepath)
                
                logger.info(f"Downloaded {filename} ({file_size} bytes)")
                
                return {
                    "status": "success",
                    "url": url,
                    "filepath": filepath,
                    "filename": filename,
                    "file_size": file_size,
                    "file_hash": file_hash,
                    "content_type": content_type,
                    "etag": response.headers.get("ETag"),
                    "last_modified": response.headers.get("Last-Modified"),
                    "downloaded_at": datetime.utcnow().isoformat()
                }
            
            except requests.exceptions.Timeout as e:
                last_error = f"Download timeout"
                logger.warning(f"Timeout downloading {url} (attempt {attempt + 1}/{retry_count})")
                if attempt < retry_count - 1:
                    import time
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
            
            except requests.exceptions.RequestException as e:
                last_error = str(e)
                logger.warning(f"Error downloading {url}: {str(e)} (attempt {attempt + 1}/{retry_count})")
                if attempt < retry_count - 1:
                    import time
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
            
            except Exception as e:
                last_error = f"Unexpected error: {str(e)}"
                logger.warning(f"Unexpected error downloading {url}: {str(e)} (attempt {attempt + 1}/{retry_count})")
                if attempt < retry_count - 1:
                    import time
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
        
        # All retries failed
        logger.error(f"Failed to download {url} after {retry_count} attempts: {last_error}")
        return {
            "status": "error",
            "url": url,
            "error": last_error,
            "attempts": retry_count,
            "downloaded_at": datetime.utcnow().isoformat()
        }
    
    def download_batch(self, urls: list,
                      max_concurrent: int = 5) -> Dict[str, Any]:
        """
        Download multiple documents
        
        Args:
            urls: List of document URLs
            max_concurrent: Maximum concurrent downloads
        
        Returns:
            Dict with batch download results
        """
        results = {
            "total": len(urls),
            "successful": 0,
            "failed": 0,
            "downloads": []
        }
        
        for url in urls:
            result = self.download_document(url)
            results["downloads"].append(result)
            
            if result["status"] == "success":
                results["successful"] += 1
            else:
                results["failed"] += 1
        
        logger.info(f"Batch download complete: {results['successful']}/{results['total']} successful")
        return results
    
    def _generate_filename(self, url: str) -> str:
        """
        Generate filename from URL
        
        Args:
            url: Document URL
        
        Returns:
            Generated filename
        """
        # Extract filename from URL
        url_parts = url.split('/')
        filename = url_parts[-1]
        
        # Remove query parameters
        if '?' in filename:
            filename = filename.split('?')[0]
        
        # If no extension, add .pdf
        if '.' not in filename:
            filename += '.pdf'
        
        # Add timestamp to avoid collisions
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        name, ext = os.path.splitext(filename)
        filename = f"{timestamp}_{name}{ext}"
        
        # Sanitize filename
        filename = self._sanitize_filename(filename)
        
        return filename
    
    def _sanitize_filename(self, filename: str) -> str:
        """Remove invalid characters from filename"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    def _get_user_agent(self, attempt: int = 0) -> str:
        """
        Get user agent string, rotating through different ones on retry
        
        Args:
            attempt: Retry attempt number
        
        Returns:
            User agent string
        """
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'BEACON Policy Intelligence Bot/1.0 (Educational Research)',
        ]
        return user_agents[attempt % len(user_agents)]
    
    def _calculate_file_hash(self, filepath: str) -> str:
        """
        Calculate SHA256 hash of file for deduplication
        
        Args:
            filepath: Path to file
        
        Returns:
            SHA256 hash string
        """
        sha256_hash = hashlib.sha256()
        
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        
        return sha256_hash.hexdigest()
    
    def cleanup_downloads(self, older_than_days: int = 7):
        """
        Clean up old downloaded files
        
        Args:
            older_than_days: Delete files older than this many days
        """
        try:
            current_time = datetime.utcnow().timestamp()
            cutoff_time = current_time - (older_than_days * 24 * 60 * 60)
            
            deleted_count = 0
            
            for filename in os.listdir(self.download_dir):
                filepath = os.path.join(self.download_dir, filename)
                
                if os.path.isfile(filepath):
                    file_time = os.path.getmtime(filepath)
                    
                    if file_time < cutoff_time:
                        os.remove(filepath)
                        deleted_count += 1
                        logger.info(f"Deleted old file: {filename}")
            
            logger.info(f"Cleanup complete: {deleted_count} files deleted")
        
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")
    
    def get_file_info(self, filepath: str) -> Dict[str, Any]:
        """
        Get information about a downloaded file
        
        Args:
            filepath: Path to file
        
        Returns:
            Dict with file information
        """
        try:
            stat = os.stat(filepath)
            
            return {
                "filepath": filepath,
                "filename": os.path.basename(filepath),
                "size": stat.st_size,
                "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "hash": self._calculate_file_hash(filepath)
            }
        
        except Exception as e:
            logger.error(f"Error getting file info: {str(e)}")
            return {"error": str(e)}
