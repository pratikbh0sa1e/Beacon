import fitz
from docx import Document as DocxDocument
from pptx import Presentation
from PIL import Image
import io
import os
from pptx import Presentation

# Cloud OCR service for deployment
def get_cloud_ocr():
    """Get cloud OCR service instance"""
    try:
        from backend.utils.cloud_ocr_service import get_ocr_service
        return get_ocr_service()
    except ImportError:
        return None

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF using PyMuPDF (fitz) with per-page OCR fallback.
    """
    import tempfile
    parts = []
    doc = fitz.open(file_path)
    ocr_service = None
    
    try:
        for page in doc:
            page_text = (page.get_text() or "").strip()
            if page_text:
                parts.append(page_text)
                continue
            
            # Scanned/image-only page — render to PNG and run OCR
            if ocr_service is None:
                ocr_service = get_cloud_ocr()
            if not ocr_service:
                continue
            
            temp_path = None
            try:
                pix = page.get_pixmap(dpi=200)
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
                    temp_path = temp_file.name
                    temp_file.write(pix.tobytes("png"))
                ocr_result = ocr_service.extract_text_from_image(temp_path)
                ocr_text = (ocr_result.get("text") or "").strip()
                if ocr_text:
                    parts.append(ocr_text)
            except Exception as e:
                print(f"OCR failed on page {page.number + 1}: {e}")
            finally:
                if temp_path and os.path.exists(temp_path):
                    os.unlink(temp_path)
    finally:
        doc.close()
    
    return "\n\n".join(parts).strip()

def extract_text_from_docx(file_path: str) -> str:
    """Extract text from DOCX"""
    doc = DocxDocument(file_path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text.strip()

def extract_text_from_image(file_path: str) -> str:
    """Extract text from image using Cloud OCR"""
    ocr_service = get_cloud_ocr()
    if ocr_service:
        try:
            result = ocr_service.extract_text_from_image(file_path)
            return result.get("text", "")
        except Exception as e:
            print(f"OCR failed: {e}")
            return ""
    else:
        print("OCR service not available")
        return ""

def extract_text_from_pptx(file_path: str) -> str:
    """Extract text from PPTX"""
    prs = Presentation(file_path)
    text_parts = []
    
    for slide_num, slide in enumerate(prs.slides, 1):
        slide_text = []
        
        # Extract text from shapes
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                slide_text.append(shape.text)
            
            # Extract text from tables
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        if cell.text:
                            slide_text.append(cell.text)
        
        # Add slide separator
        if slide_text:
            text_parts.append(f"--- Slide {slide_num} ---\n" + "\n".join(slide_text))
    
    return "\n\n".join(text_parts).strip()


def extract_text_from_txt(file_path: str) -> str:
    """Extract text from plain text file"""
    try:
        # Try UTF-8 first (most common)
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except UnicodeDecodeError:
        # Fallback to latin-1 if UTF-8 fails
        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read().strip()
        except Exception as e:
            raise ValueError(f"Failed to read text file: {str(e)}")

def extract_text(file_path: str, file_type: str) -> str:
    """
    Main extraction function
    LEGACY METHOD - Returns only text string
    Use extract_text_enhanced() for new uploads with OCR metadata
    """
    if file_type == "pdf":
        return extract_text_from_pdf(file_path)
    elif file_type == "docx":
        return extract_text_from_docx(file_path)
    elif file_type == "pptx":
        return extract_text_from_pptx(file_path)
    elif file_type == "txt":
        return extract_text_from_txt(file_path)
    elif file_type in ["jpeg", "jpg", "png"]:
        return extract_text_from_image(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")


def extract_text_enhanced(file_path: str, file_type: str, use_ocr=True):
    """
    Enhanced extraction with OCR support and metadata
    
    Args:
        file_path: Path to file
        file_type: File extension
        use_ocr: Whether to use enhanced OCR for scanned docs
        
    Returns:
        dict: {
            'text': str,
            'is_scanned': bool,
            'ocr_metadata': dict or None
        }
    """
    file_type = file_type.lower()
    
    # For non-OCR file types, use legacy extraction
    if file_type in ["docx", "pptx", "txt"]:
        if file_type == "docx":
            text = extract_text_from_docx(file_path)
        elif file_type == "pptx":
            text = extract_text_from_pptx(file_path)
        else:
            text = extract_text_from_txt(file_path)
            
        return {
            'text': text,
            'is_scanned': False,
            'ocr_metadata': None
        }
    
    # For PDFs: extract native text per page and ONLY render+OCR scanned pages!
    # (Never send raw PDF bytes directly to Vision images:annotate.)
    if file_type == "pdf":
        import tempfile
        parts = []
        ocr_pages = 0
        ocr_service = None
        last_ocr_meta = None
        doc = fitz.open(file_path)
        try:
            for page in doc:
                page_text = (page.get_text() or "").strip()
                if len(page_text) >= 30 or not use_ocr:
                    if page_text:
                        parts.append(page_text)
                    continue

                if ocr_service is None:
                    ocr_service = get_cloud_ocr()
                if not ocr_service:
                    if page_text:
                        parts.append(page_text)
                    continue

                temp_path = None
                try:
                    pix = page.get_pixmap(dpi=200)
                    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
                        temp_path = tf.name
                        tf.write(pix.tobytes("png"))
                    res = ocr_service.extract_text_from_image(temp_path, language="en")
                    extracted = (res.get("text") or "").strip()
                    if extracted:
                        parts.append(extracted)
                        ocr_pages += 1
                        last_ocr_meta = res
                    elif page_text:
                        parts.append(page_text)
                except Exception as e:
                    print(f"OCR failed on PDF page {page.number + 1}: {e}")
                    if page_text:
                        parts.append(page_text)
                finally:
                    if temp_path and os.path.exists(temp_path):
                        os.unlink(temp_path)
        finally:
            doc.close()

        return {
            'text': "\n\n".join(parts).strip(),
            'is_scanned': ocr_pages > 0,
            'ocr_metadata': (
                {**(last_ocr_meta or {}), 'ocr_pages': ocr_pages}
                if ocr_pages > 0
                else None
            ),
        }

    # For image files, run Cloud OCR Service (with Gemini multimodal fallback)
    if use_ocr and file_type in ["jpg", "jpeg", "png", "tiff", "bmp"]:
        try:
            from backend.utils.cloud_ocr_service import get_ocr_service
            
            ocr_service = get_ocr_service()
            result = ocr_service.extract_text_from_image(file_path, language="en")
            
            return {
                'text': result['text'],
                'is_scanned': True,
                'ocr_metadata': result
            }
        except Exception as e:
            print(f"Cloud OCR extraction failed, falling back to legacy: {str(e)}")
            text = extract_text_from_image(file_path)
            return {
                'text': text,
                'is_scanned': True,
                'ocr_metadata': None
            }
    else:
        # Use legacy extraction
        text = extract_text(file_path, file_type)
        return {
            'text': text,
            'is_scanned': False,
            'ocr_metadata': None
        }
