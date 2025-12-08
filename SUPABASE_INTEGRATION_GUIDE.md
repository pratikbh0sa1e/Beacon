# 📦 Supabase Integration Guide - Real-Time Scraper

## Overview

This guide explains how the Real-Time Scraper integrates with Supabase for permanent document storage.

---

## 1. Supabase Architecture

### 1.1 Your Supabase Setup

```
┌─────────────────────────────────────────────────────────────────┐
│                    SUPABASE PROJECT                              │
│  https://your-project.supabase.co                               │
└─────────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
        ┌───────▼────────┐         ┌───────▼────────┐
        │   PostgreSQL   │         │    Storage     │
        │    Database    │         │   (S3-like)    │
        └────────────────┘         └────────────────┘
                │                           │
        ┌───────┴────────┐         ┌───────┴────────┐
        │                │         │                │
    ┌───▼───┐      ┌────▼────┐   │   Bucket: Docs │
    │ users │      │documents│   │                │
    │       │      │         │   │  /documents/   │
    │       │      │metadata │   │  /temp/        │
    └───────┘      └─────────┘   └────────────────┘
```

### 1.2 Storage Bucket Structure

```
Supabase Storage
└── Docs (Bucket)
    ├── documents/
    │   ├── permanent_docs/          (Existing - manually uploaded)
    │   │   ├── policy_2023.pdf
    │   │   ├── guidelines_2024.pdf
    │   │   └── ...
    │   │
    │   └── scraped_docs/            (NEW - from scraper)
    │       ├── moe_scholarship_2023.pdf
    │       ├── moe_circular_2024.pdf
    │       ├── moe_notification_2024.pdf
    │       └── ...
    │
    └── temp/                        (Temporary uploads)
        └── ...
```

---

## 2. Database Tables

### 2.1 PostgreSQL Tables (Supabase-hosted)

```sql
-- Your existing database structure
```

┌─────────────────────────────────────────────────────────────────┐
│ PostgreSQL Database │
├─────────────────────────────────────────────────────────────────┤
│ │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ users │ │
│ │ - id (PK) │ │
│ │ - name, email, password_hash │ │
│ │ - role, institution_id │ │
│ │ - approved, email_verified │ │
│ └──────────────────────────────────────────────────────────┘ │
│ │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ documents │ │
│ │ - id (PK) │ │
│ │ - filename, file_type, file_path │ │
│ │ - s3_url ← Points to Supabase Storage │ │
│ │ - extracted_text │ │
│ │ - visibility_level, institution_id │ │
│ │ - uploader_id (FK → users) │ │
│ │ - approval_status, uploaded_at │ │
│ └──────────────────────────────────────────────────────────┘ │
│ │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ document_metadata │ │
│ │ - id (PK) │ │
│ │ - document_id (FK → documents) │ │
│ │ - title, description, category │ │
│ │ - keywords, summary │ │
│ │ - embedding_status (pending/completed) │ │
│ └──────────────────────────────────────────────────────────┘ │
│ │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ document_embeddings (pgvector) │ │
│ │ - id (PK) │ │
│ │ - document_id (FK → documents) │ │
│ │ - chunk_index, chunk_text │ │
│ │ - embedding (vector 1024) │ │
│ │ - visibility_level, approval_status │ │
│ └──────────────────────────────────────────────────────────┘ │
│ │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ scraper_logs (NEW) │ │
│ │ - id (PK) │ │
│ │ - user_id (FK → users) │ │
│ │ - query, source │ │
│ │ - pdfs_found, pdfs_processed │ │
│ │ - from_cache, processing_time │ │
│ │ - status, error_message │ │
│ │ - created_at │ │
│ └──────────────────────────────────────────────────────────┘ │
│ │
└─────────────────────────────────────────────────────────────────┘

```

---

## 3. Data Flow: Scraper → Supabase

### 3.1 Temporary Storage (In-Memory)

```

┌─────────────────────────────────────────────────────────────────┐
│ Step 1: User Scrapes Document │
└─────────────────────────────────────────────────────────────────┘
↓
User Query: "scholarship guidelines 2023"
↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 2: Scraper Fetches & Processes PDF │
└─────────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────┐
│ In-Memory Cache (Python dict) │
│ │
│ cache_key: "md5(url)" │
│ { │
│ "url": "https://...", │
│ "raw_bytes": b"PDF content...", │
│ "extracted_text": "Full text...", │
│ "sections": [ │
│ {"title": "...", "content": "..."} │
│ ], │
│ "metadata": { │
│ "page_count": 15, │
│ "file_size_kb": 1024 │
│ }, │
│ "timestamp": "2024-12-08T10:30:00Z", │
│ "embeddings": null │
│ } │
└─────────────────────────────────────────┘
↓
TTL: 30 minutes
(Auto-deleted after)
↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 3: User Views Results │
│ - Document preview │
│ - Sections display │
│ - Metadata shown │
└─────────────────────────────────────────────────────────────────┘

```

### 3.2 Permanent Storage (Supabase)

```

┌─────────────────────────────────────────────────────────────────┐
│ Step 4: Admin Clicks "Save to Knowledge Base" │
└─────────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 5: Upload to Supabase Storage │
└─────────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────┐
│ Python Code: │
│ │
│ from supabase import create*client │
│ │
│ supabase = create_client( │
│ SUPABASE_URL, │
│ SUPABASE_KEY │
│ ) │
│ │
│ # Upload PDF │
│ file_path = "documents/scraped_docs/" │
│ + filename │
│ │
│ response = supabase.storage │
│ .from*("Docs") │
│ .upload( │
│ path=file*path, │
│ file=pdf_bytes, │
│ file_options={ │
│ "content-type": │
│ "application/pdf" │
│ } │
│ ) │
│ │
│ # Get URL │
│ s3_url = supabase.storage │
│ .from*("Docs") │
│ .get_public_url(file_path) │
└─────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ Supabase Storage │
│ │
│ Bucket: Docs │
│ Path: documents/scraped_docs/moe_scholarship_2023.pdf │
│ Size: 1.5 MB │
│ URL: https://your-project.supabase.co/storage/v1/object/ │
│ public/Docs/documents/scraped_docs/moe_scholarship_2023.pdf│
└─────────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 6: Insert into PostgreSQL Database │
└─────────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────┐
│ INSERT INTO documents │
│ ( │
│ filename, │
│ file_type, │
│ file_path, │
│ s3_url, │
│ extracted_text, │
│ visibility_level, │
│ institution_id, │
│ uploader_id, │
│ approval_status, │
│ uploaded_at │
│ ) │
│ VALUES │
│ ( │
│ 'moe_scholarship_2023.pdf', │
│ 'pdf', │
│ 'documents/scraped_docs/...', │
│ 'https://...supabase.co/...', │
│ 'Full extracted text...', │
│ 'public', │
│ 1, │
│ 5, │
│ 'approved', │
│ NOW() │
│ ); │
│ │
│ -- Returns document_id = 456 │
└─────────────────────────────────────────┘
↓
┌─────────────────────────────────────────┐
│ INSERT INTO document_metadata │
│ ( │
│ document_id, │
│ title, │
│ description, │
│ category, │
│ embedding_status │
│ ) │
│ VALUES │
│ ( │
│ 456, │
│ 'MoE Scholarship Guidelines 2023', │
│ 'Comprehensive guidelines...', │
│ 'policy', │
│ 'pending' │
│ ); │
└─────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 7: Document Now Available │
│ - Accessible via /documents/456 │
│ - Visible in document explorer │
│ - Available for RAG queries │
│ - Embeddings generated on first query (lazy) │
└─────────────────────────────────────────────────────────────────┘

````

---

## 4. Supabase Configuration

### 4.1 Environment Variables

```env
# .env file
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-anon-key-here
SUPABASE_BUCKET_NAME=Docs
````

### 4.2 Bucket Configuration

**Bucket Name:** `Docs`

**Settings:**

- **Public:** No (private bucket)
- **File size limit:** 50 MB
- **Allowed MIME types:**
  - `application/pdf`
  - `application/msword`
  - `application/vnd.openxmlformats-officedocument.wordprocessingml.document`
  - `application/vnd.ms-powerpoint`
  - `application/vnd.openxmlformats-officedocument.presentationml.presentation`

**Policies:**

```sql
-- Allow authenticated users to read
CREATE POLICY "Allow authenticated read"
ON storage.objects FOR SELECT
TO authenticated
USING (bucket_id = 'Docs');

-- Allow admins to upload
CREATE POLICY "Allow admin upload"
ON storage.objects FOR INSERT
TO authenticated
WITH CHECK (
  bucket_id = 'Docs' AND
  auth.jwt() ->> 'role' IN ('developer', 'ministry_admin', 'university_admin')
);
```

### 4.3 Python Client Setup

```python
# backend/utils/supabase_storage.py

from supabase import create_client, Client
import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET_NAME", "Docs")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def upload_to_supabase(file_bytes: bytes, file_path: str, content_type: str = "application/pdf"):
    """Upload file to Supabase Storage"""
    try:
        response = supabase.storage.from_(SUPABASE_BUCKET).upload(
            path=file_path,
            file=file_bytes,
            file_options={"content-type": content_type}
        )

        # Get public URL
        url = supabase.storage.from_(SUPABASE_BUCKET).get_public_url(file_path)

        return url
    except Exception as e:
        raise Exception(f"Supabase upload failed: {str(e)}")

def download_from_supabase(file_path: str):
    """Download file from Supabase Storage"""
    try:
        response = supabase.storage.from_(SUPABASE_BUCKET).download(file_path)
        return response
    except Exception as e:
        raise Exception(f"Supabase download failed: {str(e)}")

def delete_from_supabase(file_path: str):
    """Delete file from Supabase Storage"""
    try:
        supabase.storage.from_(SUPABASE_BUCKET).remove([file_path])
        return True
    except Exception as e:
        raise Exception(f"Supabase delete failed: {str(e)}")
```

---

## 5. Complete Integration Example

### 5.1 Save Scraped Document to Supabase

```python
# backend/routers/scraper_router.py

@router.post("/save-to-knowledge-base")
async def save_scraped_document(
    request: SaveToKnowledgeBaseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Save scraped document permanently to Supabase + Database"""

    # 1. Check admin role
    check_admin_role(current_user)

    # 2. Get from cache
    cached_doc = scraper_cache.get(request.url)
    if not cached_doc:
        raise HTTPException(
            status_code=404,
            detail="Document not in cache. Please scrape it first."
        )

    # 3. Generate filename
    filename = request.url.split('/')[-1]
    if not filename.endswith('.pdf'):
        filename += '.pdf'

    # 4. Upload to Supabase Storage
    file_path = f"documents/scraped_docs/{filename}"
    try:
        s3_url = upload_to_supabase(
            file_bytes=cached_doc.raw_bytes,
            file_path=file_path,
            content_type="application/pdf"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload to Supabase: {str(e)}"
        )

    # 5. Insert into documents table
    document = Document(
        filename=filename,
        file_type="pdf",
        file_path=file_path,
        s3_url=s3_url,
        extracted_text=cached_doc.extracted_text,
        visibility_level=request.visibility or "public",
        institution_id=current_user.institution_id,
        uploader_id=current_user.id,
        approval_status="approved",  # Auto-approved for scraped docs
        uploaded_at=datetime.utcnow()
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    # 6. Insert metadata
    metadata = DocumentMetadata(
        document_id=document.id,
        title=request.title or filename,
        description=request.description or f"Scraped from {request.url}",
        category=request.category or "government_document",
        embedding_status="pending"  # Will be embedded lazily
    )
    db.add(metadata)
    db.commit()

    # 7. Log the save action
    audit_log = AuditLog(
        user_id=current_user.id,
        action="save_scraped_document",
        details=f"Saved {filename} from scraper to knowledge base"
    )
    db.add(audit_log)
    db.commit()

    return {
        "success": True,
        "message": "Document saved to knowledge base",
        "document_id": document.id,
        "url": request.url,
        "s3_url": s3_url,
        "title": metadata.title
    }
```

---

## 6. Querying Saved Documents

### 6.1 List All Scraped Documents

```sql
SELECT
    d.id,
    d.filename,
    d.s3_url,
    dm.title,
    dm.description,
    d.uploaded_at,
    u.name as uploader_name
FROM documents d
JOIN document_metadata dm ON d.id = dm.document_id
JOIN users u ON d.uploader_id = u.id
WHERE d.file_path LIKE 'documents/scraped_docs/%'
ORDER BY d.uploaded_at DESC;
```

### 6.2 Get Document with Embeddings

```sql
SELECT
    d.id,
    d.filename,
    d.s3_url,
    dm.title,
    dm.embedding_status,
    COUNT(de.id) as embedding_count
FROM documents d
JOIN document_metadata dm ON d.id = dm.document_id
LEFT JOIN document_embeddings de ON d.id = de.document_id
WHERE d.id = 456
GROUP BY d.id, d.filename, d.s3_url, dm.title, dm.embedding_status;
```

---

## 7. Monitoring Supabase Usage

### 7.1 Storage Usage

```sql
-- Total storage used by scraped docs
SELECT
    SUM(LENGTH(raw_bytes)) / 1024 / 1024 as total_mb
FROM (
    SELECT s3_url, LENGTH(extracted_text) as raw_bytes
    FROM documents
    WHERE file_path LIKE 'documents/scraped_docs/%'
) as subquery;
```

### 7.2 Supabase Dashboard

Access: https://app.supabase.com/project/your-project-id

**Monitor:**

- Storage usage (MB/GB)
- API requests
- Database connections
- Bandwidth usage

---

## 8. Backup & Recovery

### 8.1 Backup Scraped Documents

```bash
# Download all scraped docs from Supabase
supabase storage download Docs documents/scraped_docs/ --recursive
```

### 8.2 Restore from Backup

```bash
# Upload backup to Supabase
supabase storage upload Docs documents/scraped_docs/ --recursive
```

---

## Summary

✅ **Temporary Storage:** In-memory cache (30 min)  
✅ **Permanent Storage:** Supabase Storage + PostgreSQL  
✅ **File Management:** Upload, download, delete via Supabase API  
✅ **Database Integration:** documents, document_metadata, document_embeddings  
✅ **Access Control:** Private bucket with RLS policies  
✅ **Monitoring:** Supabase dashboard + SQL queries

**Status:** ✅ Fully Integrated

---

**Version:** 1.0.0  
**Last Updated:** December 8, 2024
