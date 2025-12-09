# Web Scraping System - Complete Flow & Database Schema

## System Overview

The web scraping system automatically discovers, downloads, and processes documents from government and educational websites.

---

## Complete Flow

```
1. SOURCE CONFIGURATION → Admin configures WebScrapingSource (URL, keywords, frequency)
   ↓
2. SCRAPING INITIATION → User/Scheduler triggers scrape via API
   ↓
3. DOCUMENT DISCOVERY → WebScraper finds PDF/DOC links, applies keyword filter
   ↓
4. PROVENANCE CREATION → ProvenanceTracker calculates credibility (1-10), determines source type
   ↓
5. DOCUMENT DOWNLOAD → PDFDownloader downloads to temp_downloads/, calculates SHA256 hash
   ↓
6. DATABASE STORAGE → Store in Document, ScrapedDocument, WebScrapingLog tables
   ↓
7. TEXT EXTRACTION → Extract text, detect if scanned
   ↓
8. OCR PROCESSING → If scanned: apply EasyOCR, calculate confidence, store in OCRResult
   ↓
9. METADATA EXTRACTION → LLM extracts title, department, keywords → DocumentMetadata
   ↓
10. VERSION DETECTION → Detect amendments, group into DocumentFamily
   ↓
11. QUALITY REVIEW → If low confidence: add to ReviewQueue
   ↓
12. EMBEDDING (Lazy) → On first query: chunk text, generate embeddings (BGE-M3)
   ↓
13. READY FOR SEARCH → Document searchable via RAG
```

---

## Database Schema

### 1. WebScrapingSource

Configured web sources for scraping.

**Key Fields:**

- `name`, `url`, `description`
- `keywords` (TEXT[]): Filter documents
- `credibility_score` (1-10)
- `scraping_enabled`, `scraping_frequency`
- `verified`, `verified_by_user_id`
- `last_scraped_at`, `total_documents_scraped`

**Indexes:**

- `idx_web_sources_enabled`
- `idx_web_sources_verified`

---

### 2. WebScrapingLog

Logs each scraping operation.

**Key Fields:**

- `source_id` (FK), `source_name`
- `status` (success/failed/partial)
- `documents_found`, `documents_downloaded`, `documents_processed`
- `scrape_duration_seconds`
- `started_at`, `completed_at`

**Indexes:**

- `idx_web_scrape_logs_source_date`
- `idx_web_scrape_logs_status`

---

### 3. ScrapedDocument

Tracks provenance of scraped documents.

**Key Fields:**

- `document_id` (FK, unique)
- `source_id` (FK)
- `source_url`, `source_domain`
- `credibility_score`
- `file_hash` (SHA256 for deduplication)
- `provenance_metadata` (JSONB)

**Indexes:**

- `idx_scraped_docs_source`
- `idx_scraped_docs_hash`

**Provenance Metadata Example:**

```json
{
  "source_type": "government",
  "verified": true,
  "ingestion_method": "web_scraping",
  "matched_keywords": ["policy", "education"],
  "credibility_score": 9
}
```

---

### 4. ScrapingJob

Tracks bulk scraping jobs.

**Key Fields:**

- `job_type` (bulk/incremental/single_source)
- `status` (pending/running/completed/failed)
- `source_ids` (INTEGER[])
- `sources_total`, `sources_completed`, `sources_failed`
- `documents_found`, `documents_added`, `duplicates_skipped`
- `job_metadata` (JSONB)

**Indexes:**

- `idx_scraping_jobs_status`
- `idx_scraping_jobs_created`

---

### 5. Document (Scraping Fields)

Core document table with scraping additions.

**Scraping-Specific Fields:**

- `scraped_from_url` (VARCHAR 500)
- `file_hash` (VARCHAR 64) - SHA256
- `is_scanned` (BOOLEAN)
- `ocr_status` (VARCHAR 20)
- `ocr_confidence` (FLOAT)
- `document_family_id` (FK)
- `version_number`, `version_date`
- `is_latest_version`

**Indexes:**

- `idx_doc_file_hash`
- `idx_doc_family`

---

### 6. OCRResult

OCR processing results.

**Key Fields:**

- `document_id` (FK)
- `engine_used` (easyocr/tesseract)
- `confidence_score`, `extraction_time`
- `language_detected`
- `needs_review` (BOOLEAN)
- `processed_result` (TEXT)
- `reviewed_by`, `reviewed_at`

**Indexes:**

- `idx_ocr_needs_review`
- `idx_ocr_confidence`

---

### 7. DocumentFamily

Groups related document versions.

**Key Fields:**

- `canonical_title`
- `category` (policy/circular/notification)
- `ministry`
- `family_centroid_embedding` (VECTOR 1024)

**Indexes:**

- `idx_families_category`
- `idx_families_ministry`

---

### 8. DocumentAmendment

Tracks amendment relationships.

**Key Fields:**

- `parent_document_id` (FK)
- `amendment_document_id` (FK)
- `amendment_type` (supersedes/amends/supplements)
- `amendment_date`
- `detected_by` (manual/auto_semantic/auto_filename)
- `confidence_score`

**Indexes:**

- `idx_amendments_parent`
- `idx_amendments_type`

**Unique Constraint:**

- `(parent_document_id, amendment_document_id)`

---

### 9. ReviewQueue

Documents needing manual review.

**Key Fields:**

- `document_id` (FK)
- `reason` (low_ocr_confidence/amendment_detection/quality_issues)
- `confidence_score`
- `priority` (1-10)
- `status` (pending/in_review/approved/rejected)
- `review_notes`
- `reviewed_by_user_id`, `reviewed_at`

**Indexes:**

- `idx_review_queue_status`
- `idx_review_queue_priority`
- `idx_review_queue_reason`

---

### 10. DocumentChunk

Text chunks for embedding.

**Key Fields:**

- `document_id` (FK)
- `chunk_index`, `chunk_text`
- `section_title`
- `chunk_tokens`, `page_number`

**Indexes:**

- `idx_chunks_document`
- `idx_chunks_section`

**Unique Constraint:**

- `(document_id, chunk_index)`

---

### 11. DocumentEmbedding

Vector embeddings for search.

**Key Fields:**

- `document_id` (FK)
- `chunk_id` (FK)
- `chunk_index`, `chunk_text`
- `embedding` (VECTOR 1024) - BGE-M3
- `visibility_level`, `institution_id`, `approval_status` (denormalized)
- `chunk_metadata` (JSONB)

**Indexes:**

- `idx_doc_chunk`
- `idx_visibility_institution`
- `idx_approval_status`

---

## Components

### 1. WebScraper

- Scrapes pages for document links
- Applies keyword filtering
- Extracts page metadata

### 2. ProvenanceTracker

- Calculates credibility scores
- Determines source type
- Creates provenance records

**Credibility Scores:**

- `.gov.in`: 9-10
- `.ac.in`/`.edu.in`: 8
- `.nic.in`: 8
- Unknown: 5

### 3. PDFDownloader

- Downloads documents
- Calculates SHA256 hash
- Stores in `temp_downloads/`

### 4. WebSourceManager

- Orchestrates scraping
- Manages multiple sources
- Coordinates components

### 5. LazyEmbedder

- Embeds on-demand during queries
- Chunks text (AdaptiveChunker)
- Generates embeddings (BGE-M3, 1024-dim)
- Batch size: 128 for GPU

---

## API Endpoints

```python
# Scrape source
POST /api/web-scraping/scrape
Body: {"url": "...", "source_name": "...", "keywords": [...]}

# Get sources
GET /api/web-scraping/sources

# Get stats
GET /api/web-scraping/stats

# Get logs
GET /api/web-scraping/logs?limit=10

# Get scraped documents
GET /api/web-scraping/scraped-documents?limit=20

# Download document
GET /api/web-scraping/download-document?url=<url>

# Create source
POST /api/web-scraping/sources
Body: {"name": "...", "url": "...", "keywords": [...]}

# Update source
PUT /api/web-scraping/sources/{id}

# Delete source
DELETE /api/web-scraping/sources/{id}
```

---

## Data Flow Examples

### Example 1: Scraping AICTE

```
1. POST /api/web-scraping/scrape
   {"url": "https://www.aicte-india.org", "keywords": ["policy"]}

2. WebScraper finds 20 matching documents

3. ProvenanceTracker: credibility=9, source_type="government"

4. PDFDownloader: saves to temp_downloads/, hash="a1b2c3..."

5. Database:
   - Document: id=247, file_hash="a1b2c3..."
   - ScrapedDocument: document_id=247, credibility_score=9
   - WebScrapingLog: status="success", documents_found=20

6. Text extraction + OCR (if scanned)

7. Metadata extraction (LLM)

8. Ready for search (lazy embedding on first query)
```

### Example 2: Deduplication

```
1. Document A from source 1: hash="abc123"
2. Same document from source 2: hash="abc123" (duplicate!)
3. System skips storage, links both sources
Result: One document, multiple provenance records
```

### Example 3: Low Confidence OCR

```
1. OCR confidence: 0.45 (low!)
2. Add to ReviewQueue: reason="low_ocr_confidence", priority=7
3. Admin reviews via /admin/review-queue
4. Approves/rejects → status updated
```

---

## Summary

### Key Features

- Automated discovery with keyword filtering
- Provenance tracking with credibility scores
- Hash-based deduplication
- Quality control via review queue
- Lazy embedding for efficiency
- Version detection and amendment tracking

### Database Tables (11)

1. `web_scraping_sources` - Source config
2. `web_scraping_logs` - Operation logs
3. `scraped_documents` - Provenance
4. `scraping_jobs` - Bulk jobs
5. `documents` - Core storage
6. `ocr_results` - OCR data
7. `document_families` - Version groups
8. `document_amendments` - Relationships
9. `review_queue` - Quality review
10. `document_chunks` - Text chunks
11. `document_embeddings` - Vectors

### Performance

- Batch size: 128 (GPU)
- Lazy embedding (on-demand)
- Hash deduplication
- Indexed queries
- Connection pooling
