"""
PDF Processor for Real-Time Scraping
Downloads, extracts text, and sections from PDFs
"""

import io
import re
from typing import List, Dict, Optional, Tuple
import requests
from PyPDF2 import PdfReader
import fitz  # PyMuPDF
from datetime import datetime


class PDFProcessor:
    """
    Handles PDF downloading, text extraction, and section parsing
    """
    
    def __init__(
        self,
        max_size_mb: int = 10,
        timeout_seconds: int = 30,
        use_ocr: bool = True
    ):
        self.max_size_mb = max_size_mb
        self.timeout_seconds = timeout_seconds
        self.use_ocr = use_ocr
    
    def download_pdf(self, url: str) -> Tuple[Optional[bytes], Optional[str]]:
        """
        Download PDF from URL
        
        Returns:
            (pdf_bytes, error_message)
        """
        try:
            # Head request to check size
            head_response = requests.head(url, timeout=10, allow_redirects=True)
            content_length = head_response.headers.get('content-length')
            
            if content_length:
                size_mb = int(content_length) / (1024 * 1024)
                if size_mb > self.max_size_mb:
                    return None, f"PDF too large: {size_mb:.2f}MB (max {self.max_size_mb}MB)"
            
            # Download PDF
            response = requests.get(
                url,
                timeout=self.timeout_seconds,
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            )
            response.raise_for_status()
            
            # Verify it's a PDF
            if not response.content.startswith(b'%PDF'):
                return None, "Downloaded file is not a valid PDF"
            
            return response.content, None
            
        except requests.Timeout:
            return None, f"Download timeout after {self.timeout_seconds}s"
        except requests.RequestException as e:
            return None, f"Download failed: {str(e)}"
        except Exception as e:
            return None, f"Unexpected error: {str(e)}"
    
    def extract_text_pypdf(self, pdf_bytes: bytes) -> Tuple[str, int]:
        """
        Extract text using PyPDF2
        
        Returns:
            (text, page_count)
        """
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            reader = PdfReader(pdf_file)
            
            text_parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            
            return "\n\n".join(text_parts), len(reader.pages)
        except Exception as e:
            return "", 0
    
    def extract_text_pymupdf(self, pdf_bytes: bytes) -> Tuple[str, int, List[int]]:
        """
        Extract text using PyMuPDF (better for complex PDFs)
        
        Returns:
            (text, page_count, pages_with_no_text)
        """
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            doc = fitz.open(stream=pdf_file, filetype="pdf")
            
            text_parts = []
            pages_with_no_text = []
            
            for page_num, page in enumerate(doc):
                text = page.get_text()
                if text.strip():
                    text_parts.append(text)
                else:
                    pages_with_no_text.append(page_num)
            
            doc.close()
            return "\n\n".join(text_parts), len(doc), pages_with_no_text
            
        except Exception as e:
            return "", 0, []
    
    def extract_text_with_ocr(self, pdf_bytes: bytes, pages_to_ocr: List[int]) -> str:
        """
        Extract text from specific pages using OCR (fallback)
        
        Args:
            pdf_bytes: PDF file bytes
            pages_to_ocr: List of page numbers that need OCR
        
        Returns:
            Extracted text from OCR
        """
        if not self.use_ocr or not pages_to_ocr:
            return ""
        
        try:
            import easyocr
            
            pdf_file = io.BytesIO(pdf_bytes)
            doc = fitz.open(stream=pdf_file, filetype="pdf")
            
            reader = easyocr.Reader(['en', 'hi'])  # English and Hindi
            ocr_texts = []
            
            for page_num in pages_to_ocr[:5]:  # Limit to first 5 pages needing OCR
                if page_num < len(doc):
                    page = doc[page_num]
                    pix = page.get_pixmap()
                    img_bytes = pix.tobytes("png")
                    
                    # OCR
                    result = reader.readtext(img_bytes, detail=0)
                    ocr_texts.append(" ".join(result))
            
            doc.close()
            return "\n\n".join(ocr_texts)
            
        except ImportError:
            return ""
        except Exception as e:
            return ""
    
    def extract_sections(self, text: str) -> List[Dict[str, str]]:
        """
        Extract logical sections from text based on headings
        
        Returns:
            List of sections with title and content
        """
        sections = []
        
        # Split by common heading patterns
        # Pattern 1: All caps lines (SECTION TITLE)
        # Pattern 2: Numbered sections (1. Title, 1.1 Title)
        # Pattern 3: Bold markers (if preserved)
        
        lines = text.split('\n')
        current_section = {"title": "Introduction", "content": []}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line is a heading
            is_heading = False
            
            # All caps (at least 3 words)
            if line.isupper() and len(line.split()) >= 3:
                is_heading = True
            
            # Numbered section (1., 1.1, etc.)
            elif re.match(r'^\d+\.(\d+\.)*\s+[A-Z]', line):
                is_heading = True
            
            # Short line ending with colon
            elif len(line) < 100 and line.endswith(':') and line[0].isupper():
                is_heading = True
            
            if is_heading:
                # Save previous section
                if current_section["content"]:
                    sections.append({
                        "title": current_section["title"],
                        "content": "\n".join(current_section["content"])
                    })
                
                # Start new section
                current_section = {"title": line, "content": []}
            else:
                current_section["content"].append(line)
        
        # Add last section
        if current_section["content"]:
            sections.append({
                "title": current_section["title"],
                "content": "\n".join(current_section["content"])
            })
        
        return sections if sections else [{"title": "Full Document", "content": text}]
    
    def process_pdf(self, url: str) -> Dict:
        """
        Complete PDF processing pipeline
        
        Returns:
            {
                "success": bool,
                "url": str,
                "raw_bytes": bytes,
                "extracted_text": str,
                "sections": List[Dict],
                "metadata": Dict,
                "error": Optional[str]
            }
        """
        start_time = datetime.now()
        
        # Download
        pdf_bytes, error = self.download_pdf(url)
        if error:
            return {
                "success": False,
                "url": url,
                "error": error,
                "processing_time": (datetime.now() - start_time).total_seconds()
            }
        
        # Extract text (try PyMuPDF first, fallback to PyPDF2)
        text, page_count, pages_with_no_text = self.extract_text_pymupdf(pdf_bytes)
        
        if not text:
            text, page_count = self.extract_text_pypdf(pdf_bytes)
            pages_with_no_text = []
        
        # OCR fallback for pages with no text
        ocr_text = ""
        if pages_with_no_text and self.use_ocr:
            ocr_text = self.extract_text_with_ocr(pdf_bytes, pages_with_no_text)
            if ocr_text:
                text = text + "\n\n[OCR Extracted Content]\n" + ocr_text
        
        if not text:
            return {
                "success": False,
                "url": url,
                "error": "Could not extract text from PDF",
                "processing_time": (datetime.now() - start_time).total_seconds()
            }
        
        # Extract sections
        sections = self.extract_sections(text)
        
        # Metadata
        metadata = {
            "page_count": page_count,
            "text_length": len(text),
            "sections_count": len(sections),
            "ocr_used": bool(ocr_text),
            "ocr_pages": len(pages_with_no_text),
            "file_size_kb": len(pdf_bytes) / 1024,
            "processed_at": datetime.now().isoformat()
        }
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return {
            "success": True,
            "url": url,
            "raw_bytes": pdf_bytes,
            "extracted_text": text,
            "sections": sections,
            "metadata": metadata,
            "processing_time": processing_time,
            "error": None
        }


# Global processor instance
pdf_processor = PDFProcessor(
    max_size_mb=10,
    timeout_seconds=30,
    use_ocr=True
)
