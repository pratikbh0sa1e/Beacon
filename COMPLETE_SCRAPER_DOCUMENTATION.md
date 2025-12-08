# 📚 Complete Real-Time Scraper Documentation

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Workflow Diagrams](#workflow-diagrams)
4. [Database Schema](#database-schema)
5. [Supabase Integration](#supabase-integration)
6. [API Reference](#api-reference)
7. [Frontend Components](#frontend-components)
8. [Configuration](#configuration)
9. [Deployment](#deployment)
10. [Monitoring](#monitoring)

---

## 1. System Overview

### Purpose

Real-time government document scraper that fetches PDFs from Ministry of Education (MoE) website on-demand, processes them, and caches results for 30 minutes.

### Key Features

- ✅ Real-time scraping (no pre-indexing)
- ✅ In-memory caching (30-min TTL)
- ✅ Rate limiting (30/hour, 100/day per user)
- ✅ PDF processing with OCR fallback
- ✅ Intelligent section extraction
- ✅ Admin dashboard with monitoring
- ✅ Optional permanent storage to Supabase

### Technology Stack

**Backend:** Python 3.11+, FastAPI, SQLAlchemy, PostgreSQL  
**Frontend:** React 18, Vite, TailwindCSS  
**Storage:** Supabase S3 (for permanent docs)  
**Database:** PostgreSQL with pgvector  
**Scraping:** BeautifulSoup4, Requests  
**PDF Processing:** PyMuPDF, PyPDF2, EasyOCR

---

## 2. Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Admin Dashboard (/admin/scraper)                        │  │
│  │  - Search Query Input                                    │  │
│  │  - Results Display                                       │  │
│  │  - Cache Statistics                                      │  │
│  │  - Rate Limit Info                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓ HTTP/REST
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Scraper Router (/scraper/*)                             │  │
│  │  - Authentication & Authorization                        │  │
│  │  - Request Validation                                    │  │
│  │  - Rate Limit Checking                                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    SCRAPING LAYER                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Rate Limiter │  │ Cache Manager│  │  MoE Scraper │         │
│  │              │  │              │  │              │         │
│  │ - Per User   │  │ - In-Memory  │  │ - URL Search │         │
│  │ - Global     │  │ - 30min TTL  │  │ - PDF Links  │         │
│  │ - Stats      │  │ - Size Limit │  │ - Metadata   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   PDF PROCESSING LAYER                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ PDF Download │  │Text Extractor│  │Section Parser│         │
│  │              │  │              │  │              │         │
│  │ - Size Check │  │ - PyMuPDF    │  │ - Headings   │         │
│  │ - Timeout    │  │ - PyPDF2     │  │ - Numbered   │         │
│  │ - Validation │  │ - OCR (Easy) │  │ - Structure  │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      STORAGE LAYER                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  In-Memory   │  │  PostgreSQL  │  │   Supabase   │         │
│  │    Cache     │  │   Database   │  │   Storage    │         │
│  │              │  │              │  │              │         │
│  │ - Temp Docs  │  │ - Logs       │  │ - Permanent  │         │
│  │ - Embeddings │  │ - Metadata   │  │ - PDFs       │         │
│  │ - 30min TTL  │  │ - Users      │  │ - S3 Bucket  │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Workflow Diagrams

### 3.1 Complete End-to-End Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 0: User Sends Query                                       │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    User enters: "Show me MoE scholarship guidelines 2023"
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 1: Query Preprocessing                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    ┌─────────────────────────────────────────┐
    │ 1. Clean & normalize query              │
    │ 2. Check authentication (JWT)           │
    │ 3. Verify admin role                    │
    │ 4. Check rate limit                     │
    │    - User: 30/hour, 100/day             │
    │    - Global: 10/minute                  │
    └─────────────────────────────────────────┘
                              ↓
                    Rate Limit OK?
                    /            \
                  YES             NO → Return 429 Error
                   ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 2: Cache Check                                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    ┌─────────────────────────────────────────┐
    │ Generate cache key:                     │
    │ MD5("moe:scholarship guidelines 2023")  │
    │                                         │
    │ Check in-memory cache                   │
    └─────────────────────────────────────────┘
                              ↓
                    Cache Hit?
                    /            \
                  YES             NO
                   ↓               ↓
        Return Cached Results   Continue to Scraping
        (< 1 second)
                                  ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 3: Real-Time Scraping (MoE Website)                      │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    ┌─────────────────────────────────────────┐
    │ Step 1: Fetch MoE Pages                 │
    │ - /en/documents                         │
    │ - /en/notifications                     │
    │ - /en/circulars                         │
    │ - /en/schemes-and-programmes            │
    │                                         │
    │ Step 2: Extract PDF Links               │
    │ - Find all <a href="*.pdf">             │
    │ - Filter by query terms                 │
    │ - Validate MoE domain                   │
    │                                         │
    │ Step 3: Fallback to Google (optional)   │
    │ - site:education.gov.in filetype:pdf    │
    └─────────────────────────────────────────┘
                              ↓
                    Found PDFs?
                    /            \
                  YES             NO → Return 404 Error
                   ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 4: PDF Processing                                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    For each PDF URL (max 10):
    ┌─────────────────────────────────────────┐
    │ Step 1: Download PDF                    │
    │ - HEAD request (check size)             │
    │ - Skip if > 10MB                        │
    │ - GET request (download)                │
    │ - Timeout: 30 seconds                   │
    │                                         │
    │ Step 2: Extract Text                    │
    │ - Try PyMuPDF first                     │
    │ - Fallback to PyPDF2                    │
    │ - Identify pages with no text           │
    │                                         │
    │ Step 3: OCR Fallback (if needed)        │
    │ - Convert pages to images               │
    │ - Run EasyOCR (English + Hindi)         │
    │ - Append OCR text                       │
    │                                         │
    │ Step 4: Extract Sections                │
    │ - Detect headings (ALL CAPS)            │
    │ - Detect numbered sections (1., 1.1)    │
    │ - Detect colons (:)                     │
    │ - Group content by sections             │
    └─────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 5: Caching                                                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    ┌─────────────────────────────────────────┐
    │ Store in In-Memory Cache:               │
    │ - URL                                   │
    │ - Raw PDF bytes                         │
    │ - Extracted text                        │
    │ - Sections                              │
    │ - Metadata (pages, size, etc.)          │
    │ - Timestamp                             │
    │ - TTL: 30 minutes                       │
    │                                         │
    │ Cache Management:                       │
    │ - Enforce size limit (500MB)            │
    │ - Enforce entry limit (100 docs)        │
    │ - Evict oldest if needed                │
    └─────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 6: Response Generation                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    ┌─────────────────────────────────────────┐
    │ Return to User:                         │
    │ {                                       │
    │   "success": true,                      │
    │   "query": "scholarship guidelines",    │
    │   "documents": [                        │
    │     {                                   │
    │       "url": "...",                     │
    │       "filename": "...",                │
    │       "extracted_text": "...",          │
    │       "sections": [...],                │
    │       "metadata": {...},                │
    │       "from_cache": false,              │
    │       "processing_time": 3.2            │
    │     }                                   │
    │   ],                                    │
    │   "total_found": 5,                     │
    │   "processing_time": 15.4,              │
    │   "cache_stats": {...},                 │
    │   "rate_limit_info": {...}              │
    │ }                                       │
    └─────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 7: Database Logging                                       │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    ┌─────────────────────────────────────────┐
    │ Insert into scraper_logs:               │
    │ - user_id                               │
    │ - query                                 │
    │ - source (moe)                          │
    │ - pdfs_found                            │
    │ - pdfs_processed                        │
    │ - from_cache                            │
    │ - processing_time                       │
    │ - status (success/failed)               │
    │ - created_at                            │
    └─────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 8: Optional - Save to Knowledge Base (Admin Action)      │
└─────────────────────────────────────────────────────────────────┘
                              ↓
    Admin clicks "Save to Knowledge Base"
                              ↓
    ┌─────────────────────────────────────────┐
    │ 1. Upload PDF to Supabase Storage       │
    │    - Bucket: "Docs"                     │
    │    - Path: /documents/{filename}        │
    │                                         │
    │ 2. Insert into documents table          │
    │    - filename, file_type, s3_url        │
    │    - extracted_text                     │
    │    - visibility_level                   │
    │    - institution_id                     │
    │    - uploader_id                        │
    │    - approval_status: "approved"        │
    │                                         │
    │ 3. Insert into document_metadata        │
    │    - title, description, category       │
    │    - embedding_status: "pending"        │
    │                                         │
    │ 4. Generate embeddings (lazy)           │
    │    - Triggered on first RAG query       │
    │    - BGE-M3 embeddings (1024-dim)       │
    │    - Store in document_embeddings       │
    └─────────────────────────────────────────┘
                              ↓
            Document now available for RAG queries
```

### 3.2 Rate Limiting Workflow

```
Request Received
       ↓
┌──────────────────────────────────┐
│ Check Global Rate Limit          │
│ Max: 10 requests/minute          │
└──────────────────────────────────┘
       ↓
   Allowed?
   /      \
 YES       NO → Return 429 "Global rate limit exceeded"
  ↓
┌──────────────────────────────────┐
│ Check User Hourly Rate Limit     │
│ Max: 30 requests/hour            │
└──────────────────────────────────┘
       ↓
   Allowed?
   /      \
 YES       NO → Return 429 "Hourly limit exceeded"
  ↓
┌──────────────────────────────────┐
│ Check User Daily Rate Limit      │
│ Max: 100 requests/day            │
└──────────────────────────────────┘
       ↓
   Allowed?
   /      \
 YES       NO → Return 429 "Daily limit exceeded"
  ↓
┌──────────────────────────────────┐
│ Record Request                   │
│ - Timestamp                      │
│ - User ID                        │
└──────────────────────────────────┘
       ↓
  Proceed with Scraping
```

### 3.3 Cache Management Workflow

```
Cache Operation
       ↓
┌──────────────────────────────────┐
│ Cleanup Expired Entries          │
│ - Remove entries > 30 min old    │
└──────────────────────────────────┘
       ↓
┌──────────────────────────────────┐
│ Check Entry Limit                │
│ Max: 100 documents               │
└──────────────────────────────────┘
       ↓
   Exceeded?
   /      \
 YES       NO
  ↓         ↓
Evict      Check Size Limit
Oldest     Max: 500 MB
  ↓         ↓
  └─────────┘
       ↓
   Exceeded?
   /      \
 YES       NO
  ↓         ↓
Evict      Store Document
Oldest
  ↓
  └─────────┘
       ↓
  Update Statistics
  - Total entries
  - Total size
  - Hits/Misses
```

---

## 4. Database Schema

### 4.1 New Table: scraper_logs

```sql
CREATE TABLE scraper_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Query details
    query VARCHAR(500) NOT NULL,
    source VARCHAR(50) NOT NULL,  -- 'moe', 'ugc', etc.

    -- Results
    pdfs_found INTEGER DEFAULT 0,
    pdfs_processed INTEGER DEFAULT 0,
    from_cache BOOLEAN DEFAULT FALSE,

    -- Performance
    processing_time FLOAT,

    -- Status
    status VARCHAR(50) NOT NULL,  -- 'success', 'failed', 'partial'
    error_message TEXT,

    -- Metadata (JSONB for flexibility)
    metadata JSONB,

    -- Timestamp
    created_at TIMESTAMP DEFAULT NOW() NOT NULL
);

-- Indexes for performance
CREATE INDEX idx_scraper_logs_user_id ON scraper_logs(user_id);
CREATE INDEX idx_scraper_logs_query ON scraper_logs(query);
CREATE INDEX idx_scraper_logs_source ON scraper_logs(source);
CREATE INDEX idx_scraper_logs_from_cache ON scraper_logs(from_cache);
CREATE INDEX idx_scraper_logs_status ON scraper_logs(status);
CREATE INDEX idx_scraper_logs_created_at ON scraper_logs(created_at);
```

**Purpose:** Track all scraping events for monitoring and analytics

**Example Data:**

```json
{
  "id": 1,
  "user_id": 5,
  "query": "scholarship guidelines 2023",
  "source": "moe",
  "pdfs_found": 5,
  "pdfs_processed": 5,
  "from_cache": false,
  "processing_time": 15.4,
  "status": "success",
  "error_message": null,
  "metadata": {
    "urls": ["https://...", "https://..."],
    "cache_hit_rate": 0.0,
    "ocr_used": true
  },
  "created_at": "2024-12-08T10:30:00Z"
}
```

### 4.2 Existing Tables Used

#### users

```sql
-- Used for authentication and rate limiting
SELECT id, name, email, role, institution_id, approved
FROM users
WHERE id = ?;
```

#### documents (for permanent storage)

```sql
-- When admin saves scraped document
INSERT INTO documents (
    filename, file_type, file_path, s3_url,
    extracted_text, visibility_level,
    institution_id, uploader_id,
    approval_status, uploaded_at
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'approved', NOW());
```

#### document_metadata (for permanent storage)

```sql
-- Metadata for saved documents
INSERT INTO document_metadata (
    document_id, title, description,
    category, embedding_status
) VALUES (?, ?, ?, ?, 'pending');
```

#### document_embeddings (for RAG integration)

```sql
-- Generated lazily on first query
INSERT INTO document_embeddings (
    document_id, chunk_index, chunk_text,
    embedding, visibility_level,
    institution_id, approval_status
) VALUES (?, ?, ?, ?, ?, ?, 'approved');
```

### 4.3 Database Queries

#### Query 1: Get User's Scraping History

```sql
SELECT
    query,
    source,
    pdfs_found,
    pdfs_processed,
    from_cache,
    processing_time,
    status,
    created_at
FROM scraper_logs
WHERE user_id = ?
ORDER BY created_at DESC
LIMIT 50;
```

#### Query 2: Get Scraping Statistics

```sql
SELECT
    COUNT(*) as total_scrapes,
    SUM(pdfs_processed) as total_pdfs,
    AVG(processing_time) as avg_time,
    SUM(CASE WHEN from_cache THEN 1 ELSE 0 END)::FLOAT / COUNT(*) * 100 as cache_hit_rate,
    SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END)::FLOAT / COUNT(*) * 100 as success_rate
FROM scraper_logs
WHERE created_at > NOW() - INTERVAL '7 days';
```

#### Query 3: Get Most Popular Queries

```sql
SELECT
    query,
    COUNT(*) as frequency,
    AVG(processing_time) as avg_time,
    MAX(created_at) as last_used
FROM scraper_logs
WHERE status = 'success'
GROUP BY query
ORDER BY frequency DESC
LIMIT 10;
```

---

## 5. Supabase Integration

### 5.1 Supabase Storage Structure

```
Supabase Project
└── Storage
    └── Buckets
        └── Docs (your existing bucket)
            ├── documents/
            │   ├── permanent_docs/
            │   │   ├── policy_2023.pdf
            │   │   ├── guidelines_2024.pdf
            │   │   └── ...
            │   └── scraped_docs/  (NEW - for saved scraped docs)
            │       ├── moe_scholarship_2023.pdf
            │       ├── moe_circular_2024.pdf
            │       └── ...
            └── temp/
                └── (temporary uploads)
```

### 5.2 Supabase Configuration

**Environment Variables (.env):**

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_BUCKET_NAME=Docs
```

**Bucket Settings:**

- **Name:** Docs
- **Public:** No (private bucket)
- **File size limit:** 50 MB
- **Allowed MIME types:** application/pdf, application/msword, etc.

### 5.3 Save to Supabase Workflow

```python
# When admin clicks "Save to Knowledge Base"

from backend.utils.supabase_storage import upload_to_supabase

# 1. Get cached document
cached_doc = scraper_cache.get(url)

# 2. Upload to Supabase
file_path = f"documents/scraped_docs/{filename}"
s3_url = upload_to_supabase(
    file_bytes=cached_doc.raw_bytes,
    file_path=file_path,
    content_type="application/pdf"
)

# 3. Insert into documents table
document = Document(
    filename=filename,
    file_type="pdf",
    file_path=file_path,
    s3_url=s3_url,
    extracted_text=cached_doc.extracted_text,
    visibility_level="public",
    institution_id=user.institution_id,
    uploader_id=user.id,
    approval_status="approved",  # Auto-approved for scraped docs
    uploaded_at=datetime.utcnow()
)
db.add(document)
db.commit()

# 4. Insert metadata
metadata = DocumentMetadata(
    document_id=document.id,
    title=title or filename,
    description=description,
    category=category,
    embedding_status="pending"  # Will be embedded lazily
)
db.add(metadata)
db.commit()

# 5. Document is now available for RAG queries
```

### 5.4 Supabase Storage API Calls

#### Upload File

```python
from supabase import create_client

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Upload
response = supabase.storage.from_("Docs").upload(
    path="documents/scraped_docs/file.pdf",
    file=pdf_bytes,
    file_options={"content-type": "application/pdf"}
)

# Get public URL (if bucket is public)
url = supabase.storage.from_("Docs").get_public_url(
    "documents/scraped_docs/file.pdf"
)
```

#### Download File

```python
# Download from Supabase
response = supabase.storage.from_("Docs").download(
    "documents/scraped_docs/file.pdf"
)
pdf_bytes = response
```

#### Delete File

```python
# Delete from Supabase
supabase.storage.from_("Docs").remove([
    "documents/scraped_docs/file.pdf"
])
```

### 5.5 Database Tables in Supabase (PostgreSQL)

Your existing PostgreSQL database (hosted on Supabase or elsewhere) contains:

```
PostgreSQL Database
├── users
├── institutions
├── documents  ← Scraped docs saved here
├── document_metadata  ← Metadata for scraped docs
├── document_embeddings  ← Embeddings for RAG
├── scraper_logs  ← NEW: Scraping activity logs
├── notifications
├── audit_logs
├── bookmarks
├── chat_sessions
├── chat_messages
└── ... (other tables)
```

**Connection:**

```python
# PostgreSQL connection (from .env)
DATABASE_URL = f"postgresql://{USERNAME}:{PASSWORD}@{HOST}:{PORT}/{DB_NAME}"

# Supabase Storage connection (from .env)
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-key"
```

### 5.6 Data Flow: Temporary → Permanent

```
┌─────────────────────────────────────────────────────────────┐
│ TEMPORARY STORAGE (In-Memory Cache)                         │
│ - Scraped PDFs (raw bytes)                                  │
│ - Extracted text                                            │
│ - Sections                                                  │
│ - TTL: 30 minutes                                           │
│ - No disk writes                                            │
│ - No database records                                       │
└─────────────────────────────────────────────────────────────┘
                         ↓
              Admin clicks "Save to KB"
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ PERMANENT STORAGE                                            │
│                                                              │
│ Supabase Storage (S3):                                      │
│ - Upload PDF to Docs/documents/scraped_docs/                │
│ - Get permanent URL                                         │
│                                                              │
│ PostgreSQL Database:                                         │
│ - Insert into documents table                               │
│ - Insert into document_metadata table                       │
│ - Mark embedding_status = "pending"                         │
│                                                              │
│ Result:                                                      │
│ - Document accessible via /documents/{id}                   │
│ - Available for RAG queries                                 │
│ - Embeddings generated on first query (lazy)                │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. API Reference

### 6.1 POST /scraper/scrape

**Description:** Scrape government documents in real-time

**Authentication:** Required (JWT Bearer token)

**Authorization:** Admin roles only (developer, ministry_admin, university_admin)

**Request:**

```json
{
  "query": "scholarship guidelines 2023",
  "source": "moe",
  "max_pdfs": 5,
  "force_refresh": false
}
```

**Response (Success):**

```json
{
  "success": true,
  "query": "scholarship guidelines 2023",
  "documents": [
    {
      "url": "https://education.gov.in/sites/upload_files/mhrd/files/scholarship_2023.pdf",
      "filename": "scholarship_2023.pdf",
      "extracted_text": "Full text content...",
      "sections": [
        {
          "title": "ELIGIBILITY CRITERIA",
          "content": "Students must meet the following criteria..."
        },
        {
          "title": "APPLICATION PROCESS",
          "content": "To apply for the scholarship..."
        }
      ],
      "metadata": {
        "page_count": 15,
        "text_length": 25000,
        "sections_count": 8,
        "ocr_used": false,
        "ocr_pages": 0,
        "file_size_kb": 1024.5,
        "processed_at": "2024-12-08T10:30:00Z"
      },
      "from_cache": false,
      "processing_time": 3.2
    }
  ],
  "total_found": 5,
  "from_cache": false,
  "processing_time": 15.4,
  "cache_stats": {
    "total_entries": 15,
    "total_size_mb": 45.2,
    "hits": 120,
    "misses": 31,
    "hit_rate": 79.47,
    "evictions": 5
  },
  "rate_limit_info": {
    "requests_last_hour": 6,
    "requests_last_day": 25,
    "hourly_limit": 30,
    "daily_limit": 100,
    "hourly_remaining": 24,
    "daily_remaining": 75
  }
}
```

**Response (Error - Rate Limit):**

```json
{
  "detail": "User rate limit exceeded. Max 30 requests/hour."
}
```

**Status Code:** 429

**Response (Error - No Documents):**

```json
{
  "detail": "No documents found matching query"
}
```

**Status Code:** 404

### 6.2 POST /scraper/save-to-knowledge-base

**Description:** Save scraped document permanently to database and Supabase

**Authentication:** Required

**Authorization:** Admin roles only

**Request:**

```json
{
  "url": "https://education.gov.in/sites/upload_files/mhrd/files/scholarship_2023.pdf",
  "title": "MoE Scholarship Guidelines 2023",
  "description": "Comprehensive scholarship guidelines for 2023",
  "visibility": "public",
  "category": "policy"
}
```

**Response:**

```json
{
  "success": true,
  "message": "Document saved to knowledge base",
  "url": "https://education.gov.in/sites/upload_files/mhrd/files/scholarship_2023.pdf",
  "title": "MoE Scholarship Guidelines 2023",
  "document_id": 456
}
```

### 6.3 GET /scraper/cache/stats

**Description:** Get cache statistics and list of cached documents

**Authentication:** Required

**Authorization:** Admin roles only

**Response:**

```json
{
  "cache_stats": {
    "total_entries": 15,
    "total_size_mb": 45.2,
    "max_size_mb": 500,
    "max_entries": 100,
    "ttl_minutes": 30,
    "hits": 120,
    "misses": 31,
    "hit_rate": 79.47,
    "evictions": 5
  },
  "cached_documents": [
    {
      "url": "https://education.gov.in/doc1.pdf",
      "timestamp": "2024-12-08T10:15:00Z",
      "size_kb": 1024.5,
      "has_embeddings": false,
      "sections_count": 8,
      "expires_in_minutes": 25
    }
  ]
}
```

### 6.4 POST /scraper/cache/clear

**Description:** Clear all cached documents

**Authentication:** Required

**Authorization:** Admin roles only

**Response:**

```json
{
  "success": true,
  "message": "Cache cleared successfully"
}
```

### 6.5 GET /scraper/rate-limit/stats

**Description:** Get current user's rate limit statistics

**Authentication:** Required

**Authorization:** All authenticated users

**Response:**

```json
{
  "requests_last_hour": 6,
  "requests_last_day": 25,
  "hourly_limit": 30,
  "daily_limit": 100,
  "hourly_remaining": 24,
  "daily_remaining": 75
}
```

### 6.6 GET /scraper/preview/{url}

**Description:** Preview a cached document's sections

**Authentication:** Required

**Authorization:** Admin roles only

**Parameters:**

- `url` (path): URL-encoded document URL

**Response:**

```json
{
  "url": "https://education.gov.in/doc.pdf",
  "sections": [
    {
      "title": "INTRODUCTION",
      "content": "This document outlines..."
    }
  ],
  "metadata": {
    "page_count": 15,
    "sections_count": 8
  },
  "cached_at": "2024-12-08T10:15:00Z"
}
```

---

## 7. Frontend Components

### 7.1 Component Hierarchy

```
ScraperDashboard (Page)
├── Header Section
│   ├── Title
│   └── Description
│
├── Stats Cards (4 cards)
│   ├── Cached Documents Count
│   ├── Cache Size (MB)
│   ├── Hit Rate (%)
│   └── TTL (minutes)
│
├── ScraperQueryPanel (Component)
│   ├── Query Input
│   ├── Source Dropdown
│   ├── Max PDFs Slider
│   ├── Force Refresh Checkbox
│   ├── Submit Button
│   └── Rate Limit Display
│
├── Results Section
│   ├── Results Header
│   │   ├── Query Display
│   │   ├── Total Found
│   │   └── Processing Time
│   │
│   └── Document List
│       └── ScrapedDocPreview (Component) × N
│           ├── Document Header
│           │   ├── Filename
│           │   ├── URL Link
│           │   └── Cache Badge
│           │
│           ├── Metadata Row
│           │   ├── Page Count
│           │   ├── Sections Count
│           │   ├── File Size
│           │   └── Processing Time
│           │
│           ├── Sections (Expandable)
│           │   └── Section × N
│           │       ├── Section Title
│           │       └── Section Content (collapsible)
│           │
│           └── Action Buttons
│               ├── Download PDF
│               └── Save to Knowledge Base
│
└── Cache Management Section
    ├── Table Header
    ├── Cached Documents Table
    │   ├── URL Column
    │   ├── Size Column
    │   ├── Sections Column
    │   ├── Expires In Column
    │   └── Embeddings Column
    │
    └── Clear Cache Button
```

### 7.2 State Management

```javascript
// ScraperDashboard.jsx
const [results, setResults] = useState(null);
const [cacheStats, setCacheStats] = useState(null);
const [loading, setLoading] = useState(false);

// ScraperQueryPanel.jsx
const [query, setQuery] = useState("");
const [source, setSource] = useState("moe");
const [maxPdfs, setMaxPdfs] = useState(5);
const [forceRefresh, setForceRefresh] = useState(false);
const [rateLimitInfo, setRateLimitInfo] = useState(null);

// ScrapedDocPreview.jsx
const [expanded, setExpanded] = useState(false);
const [selectedSections, setSelectedSections] = useState([]);
```

### 7.3 API Integration

```javascript
// services/scraperApi.js

import api from "./api";

const scraperApi = {
  // Scrape documents
  scrapeDocuments: async (params) => {
    const response = await api.post("/scraper/scrape", params);
    return response.data;
  },

  // Save to knowledge base
  saveToKnowledgeBase: async (params) => {
    const response = await api.post("/scraper/save-to-knowledge-base", params);
    return response.data;
  },

  // Get cache stats
  getCacheStats: async () => {
    const response = await api.get("/scraper/cache/stats");
    return response.data;
  },

  // Clear cache
  clearCache: async () => {
    const response = await api.post("/scraper/cache/clear");
    return response.data;
  },

  // Get rate limit stats
  getRateLimitStats: async () => {
    const response = await api.get("/scraper/rate-limit/stats");
    return response.data;
  },

  // Preview document
  previewDocument: async (url) => {
    const encodedUrl = encodeURIComponent(url);
    const response = await api.get(`/scraper/preview/${encodedUrl}`);
    return response.data;
  },
};

export default scraperApi;
```

### 7.4 User Interactions

#### Interaction 1: Submit Query

```
User enters query → Click "Scrape Documents"
    ↓
Show loading spinner
    ↓
API call to /scraper/scrape
    ↓
Success?
    ↓ YES
Display results
Update cache stats
Show toast notification
    ↓ NO
Show error message
```

#### Interaction 2: Expand Document

```
User clicks document card
    ↓
Toggle expanded state
    ↓
Show sections list
    ↓
User clicks section
    ↓
Toggle section content
    ↓
Show/hide section text
```

#### Interaction 3: Save to KB

```
User clicks "Save to Knowledge Base"
    ↓
Show loading state
    ↓
API call to /scraper/save-to-knowledge-base
    ↓
Success?
    ↓ YES
Show success toast
Refresh cache stats
    ↓ NO
Show error toast
```

---

## 8. Configuration

### 8.1 Backend Configuration Files

#### Agent/scraping/rate_limiter.py

```python
rate_limiter = RateLimiter(
    max_requests_per_minute=10,      # Global limit
    max_requests_per_user_per_hour=30,  # Per user/hour
    max_requests_per_user_per_day=100   # Per user/day
)
```

#### Agent/scraping/scraper_cache.py

```python
scraper_cache = ScraperCache(
    ttl_minutes=30,        # Cache lifetime
    max_size_mb=500,       # Max cache size
    max_entries=100        # Max documents
)
```

#### Agent/scraping/pdf_processor.py

```python
pdf_processor = PDFProcessor(
    max_size_mb=10,        # Max PDF size
    timeout_seconds=30,    # Download timeout
    use_ocr=True          # Enable OCR
)
```

### 8.2 Environment Variables

```env
# Database
DATABASE_HOSTNAME=your-db-host
DATABASE_PORT=5432
DATABASE_NAME=postgres
DATABASE_USERNAME=your-username
DATABASE_PASSWORD=your-password

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-key
SUPABASE_BUCKET_NAME=Docs

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440

# Google API (for Gemini)
GOOGLE_API_KEY=your-google-api-key
```

### 8.3 Adjusting Configuration

#### Increase Rate Limits

```python
# For high-traffic scenarios
rate_limiter = RateLimiter(
    max_requests_per_minute=20,      # Increased
    max_requests_per_user_per_hour=50,  # Increased
    max_requests_per_user_per_day=200   # Increased
)
```

#### Increase Cache Size

```python
# For more caching
scraper_cache = ScraperCache(
    ttl_minutes=60,        # Longer cache
    max_size_mb=1000,      # More storage
    max_entries=200        # More documents
)
```

#### Allow Larger PDFs

```python
# For larger documents
pdf_processor = PDFProcessor(
    max_size_mb=20,        # Larger PDFs
    timeout_seconds=60,    # Longer timeout
    use_ocr=True
)
```

---

## 9. Deployment

### 9.1 Pre-Deployment Checklist

- [ ] Install dependencies: `pip install beautifulsoup4 requests PyPDF2`
- [ ] Run migration: `alembic upgrade head`
- [ ] Verify environment variables in `.env`
- [ ] Test backend: `python tests/test_scraper.py`
- [ ] Build frontend: `npm run build`
- [ ] Configure Supabase bucket permissions
- [ ] Set up monitoring/logging

### 9.2 Production Deployment

#### Backend (Uvicorn)

```bash
# Production server with multiple workers
uvicorn backend.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --log-level info \
  --access-log
```

#### Frontend (Nginx)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        root /var/www/beacon/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 9.3 Docker Deployment (Optional)

#### Dockerfile (Backend)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### docker-compose.yml

```yaml
version: "3.8"

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_HOSTNAME=${DATABASE_HOSTNAME}
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_KEY=${SUPABASE_KEY}
    depends_on:
      - postgres

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=beacon
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

---

## 10. Monitoring & Analytics

### 10.1 Key Metrics to Monitor

#### Performance Metrics

```sql
-- Average processing time
SELECT AVG(processing_time) as avg_time
FROM scraper_logs
WHERE created_at > NOW() - INTERVAL '24 hours';

-- Cache hit rate
SELECT
    SUM(CASE WHEN from_cache THEN 1 ELSE 0 END)::FLOAT / COUNT(*) * 100 as hit_rate
FROM scraper_logs
WHERE created_at > NOW() - INTERVAL '24 hours';

-- Success rate
SELECT
    SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END)::FLOAT / COUNT(*) * 100 as success_rate
FROM scraper_logs
WHERE created_at > NOW() - INTERVAL '24 hours';
```

#### Usage Metrics

```sql
-- Scrapes per hour
SELECT
    DATE_TRUNC('hour', created_at) as hour,
    COUNT(*) as scrapes
FROM scraper_logs
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY hour
ORDER BY hour;

-- Most active users
SELECT
    u.name,
    u.email,
    COUNT(*) as scrapes
FROM scraper_logs sl
JOIN users u ON sl.user_id = u.id
WHERE sl.created_at > NOW() - INTERVAL '7 days'
GROUP BY u.id, u.name, u.email
ORDER BY scrapes DESC
LIMIT 10;

-- Popular queries
SELECT
    query,
    COUNT(*) as frequency
FROM scraper_logs
WHERE status = 'success'
GROUP BY query
ORDER BY frequency DESC
LIMIT 10;
```

### 10.2 Monitoring Dashboard Queries

#### System Health

```sql
-- Recent errors
SELECT
    query,
    error_message,
    created_at
FROM scraper_logs
WHERE status = 'failed'
ORDER BY created_at DESC
LIMIT 20;

-- Rate limit violations (from application logs)
-- Monitor 429 responses in access logs

-- Cache statistics (from API)
GET /scraper/cache/stats
```

### 10.3 Alerts to Set Up

1. **High Error Rate**

   - Alert if error rate > 10% in last hour
   - Query: `SELECT COUNT(*) FROM scraper_logs WHERE status='failed' AND created_at > NOW() - INTERVAL '1 hour'`

2. **Slow Processing**

   - Alert if avg processing time > 30 seconds
   - Query: `SELECT AVG(processing_time) FROM scraper_logs WHERE created_at > NOW() - INTERVAL '1 hour'`

3. **Low Cache Hit Rate**

   - Alert if cache hit rate < 50%
   - Monitor via `/scraper/cache/stats` endpoint

4. **High Rate Limit Usage**
   - Alert if user approaching daily limit
   - Monitor via rate limiter statistics

---

## 11. Troubleshooting

### 11.1 Common Issues

#### Issue: "Module not found: beautifulsoup4"

**Solution:**

```bash
pip install beautifulsoup4 requests PyPDF2
```

#### Issue: "Table 'scraper_logs' does not exist"

**Solution:**

```bash
alembic upgrade head
```

#### Issue: "Rate limit exceeded"

**Solution:**

- Wait for rate limit window to reset (1 hour)
- Or increase limits in `rate_limiter.py`

#### Issue: "No PDFs found"

**Possible Causes:**

- Query too specific
- MoE website structure changed
- Network connectivity issues

**Solution:**

- Try broader queries
- Check MoE website manually
- Verify network connectivity

#### Issue: "PDF too large"

**Solution:**

- Increase `max_size_mb` in `pdf_processor.py`
- Default is 10MB, can increase to 20MB or more

#### Issue: "Could not extract text from PDF"

**Possible Causes:**

- Scanned PDF without text layer
- Corrupted PDF
- Unsupported format

**Solution:**

- Enable OCR: `use_ocr=True` in `pdf_processor.py`
- Check PDF manually
- Try different PDF processor

### 11.2 Debug Mode

Enable debug logging:

```python
# backend/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check logs:

```bash
# Application logs
tail -f logs/app.log

# Scraper logs
tail -f Agent/agent_logs/scraper.log
```

---

## 12. Performance Optimization

### 12.1 Database Optimization

```sql
-- Add indexes for common queries
CREATE INDEX idx_scraper_logs_user_created ON scraper_logs(user_id, created_at);
CREATE INDEX idx_scraper_logs_status_created ON scraper_logs(status, created_at);

-- Vacuum and analyze
VACUUM ANALYZE scraper_logs;
```

### 12.2 Cache Optimization

```python
# Increase cache size for better hit rate
scraper_cache = ScraperCache(
    ttl_minutes=60,        # Longer cache
    max_size_mb=1000,      # More storage
    max_entries=200        # More documents
)
```

### 12.3 Concurrent Processing

```python
# Process multiple PDFs concurrently
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def process_pdfs_concurrent(urls):
    with ThreadPoolExecutor(max_workers=5) as executor:
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(executor, pdf_processor.process_pdf, url)
            for url in urls
        ]
        results = await asyncio.gather(*tasks)
    return results
```

---

## 13. Security Considerations

### 13.1 Access Control

- ✅ Admin-only access enforced
- ✅ JWT authentication required
- ✅ Role-based permissions
- ✅ Rate limiting prevents abuse

### 13.2 Data Security

- ✅ In-memory only (no disk writes)
- ✅ 30-minute auto-expiry
- ✅ HTTPS for downloads
- ✅ No sensitive data in logs
- ✅ SQL injection prevention (SQLAlchemy ORM)

### 13.3 Input Validation

```python
# Query validation
class ScrapeRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500)
    source: str = Field(default="moe")
    max_pdfs: int = Field(default=5, ge=1, le=10)
    force_refresh: bool = Field(default=False)
```

---

## 14. Future Enhancements

### Phase 2 (Planned)

- [ ] Add more sources (UGC, AICTE, NCERT)
- [ ] Automatic embedding generation
- [ ] Integration with RAG pipeline
- [ ] Scheduled scraping (daily/weekly)
- [ ] Email notifications for new documents

### Phase 3 (Advanced)

- [ ] ML-based relevance scoring
- [ ] Automatic categorization
- [ ] Multi-language support
- [ ] Table extraction from PDFs
- [ ] Citation extraction

---

## 15. Summary

### What You Have

✅ **Real-time scraping** - MoE PDFs on-demand  
✅ **In-memory caching** - 30-min TTL, zero DB strain  
✅ **Rate limiting** - 30 req/hour per user  
✅ **PDF processing** - Text + OCR fallback  
✅ **Section extraction** - Intelligent parsing  
✅ **Admin dashboard** - Full monitoring UI  
✅ **Supabase integration** - Permanent storage option  
✅ **Database logging** - Complete audit trail  
✅ **Comprehensive docs** - This guide

### Quick Start

```bash
# 1. Install dependencies
pip install beautifulsoup4 requests PyPDF2

# 2. Run migration
alembic upgrade head

# 3. Restart backend
uvicorn backend.main:app --reload

# 4. Access dashboard
# http://localhost:5173/admin/scraper
```

### Support

- **Implementation Guide:** `REAL_TIME_SCRAPER_IMPLEMENTATION.md`
- **Quick Start:** `SCRAPER_QUICK_START.md`
- **API Docs:** http://localhost:8000/docs
- **Test Suite:** `python tests/test_scraper.py`

---

**Version:** 1.0.0  
**Last Updated:** December 8, 2024  
**Status:** ✅ Production Ready

**Happy Scraping! 🚀**
