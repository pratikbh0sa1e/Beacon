# Real-Time Government Document Scraper - Implementation Guide

## 🎯 Overview

This feature enables **real-time scraping** of government documents (starting with Ministry of Education) with intelligent caching and lazy embedding support. It's optimized for free-tier databases with minimal storage overhead.

---

## ✨ Key Features

✅ **Real-time scraping** - Scrape MoE PDFs on-demand  
✅ **In-memory caching** - 30-minute TTL, no DB strain  
✅ **Rate limiting** - 30 req/hour, 100 req/day per user  
✅ **PDF processing** - Text extraction + OCR fallback  
✅ **Section extraction** - Intelligent document parsing  
✅ **Lazy embeddings** - Generate only when needed  
✅ **Admin save option** - Permanently store to knowledge base  
✅ **Monitoring dashboard** - Track scraping activity

---

## 📁 File Structure

### Backend (Python/FastAPI)

```
Agent/scraping/
├── __init__.py                 # Module initialization
├── moe_scraper.py             # MoE website scraper
├── pdf_processor.py           # PDF download & extraction
├── scraper_cache.py           # In-memory cache manager
└── rate_limiter.py            # Rate limiting logic

backend/routers/
└── scraper_router.py          # API endpoints

backend/database.py
└── ScraperLog                 # New model for logging
```

### Frontend (React)

```
frontend/src/
├── services/
│   └── scraperApi.js          # API service
├── components/scraper/
│   ├── ScraperQueryPanel.jsx  # Query interface
│   └── ScrapedDocPreview.jsx  # Document preview
└── pages/admin/
    └── ScraperDashboard.jsx   # Main dashboard
```

---

## 🚀 Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

New packages added:

- `beautifulsoup4==4.12.3` - HTML parsing
- `requests==2.32.3` - HTTP requests
- `PyPDF2==3.0.1` - PDF text extraction

### 2. Run Database Migration

```bash
# Create migration
alembic revision --autogenerate -m "Add scraper_logs table"

# Apply migration
alembic upgrade head
```

### 3. Restart Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Install Frontend Dependencies (if needed)

```bash
cd frontend
npm install
npm run dev
```

---

## 📡 API Endpoints

### POST `/scraper/scrape`

Scrape documents from government sources

**Request:**

```json
{
  "query": "scholarship guidelines 2023",
  "source": "moe",
  "max_pdfs": 5,
  "force_refresh": false
}
```

**Response:**

```json
{
  "success": true,
  "query": "scholarship guidelines 2023",
  "documents": [
    {
      "url": "https://education.gov.in/...",
      "filename": "scholarship_2023.pdf",
      "extracted_text": "...",
      "sections": [...],
      "metadata": {...},
      "from_cache": false,
      "processing_time": 3.2
    }
  ],
  "total_found": 5,
  "from_cache": false,
  "processing_time": 15.4,
  "cache_stats": {...},
  "rate_limit_info": {...}
}
```

### POST `/scraper/save-to-knowledge-base`

Save scraped document permanently (Admin only)

**Request:**

```json
{
  "url": "https://education.gov.in/doc.pdf",
  "title": "Scholarship Guidelines 2023",
  "description": "MoE scholarship guidelines",
  "visibility": "public",
  "category": "policy"
}
```

### GET `/scraper/cache/stats`

Get cache statistics (Admin only)

**Response:**

```json
{
  "cache_stats": {
    "total_entries": 15,
    "total_size_mb": 45.2,
    "hits": 120,
    "misses": 30,
    "hit_rate": 80.0,
    "ttl_minutes": 30
  },
  "cached_documents": [...]
}
```

### POST `/scraper/cache/clear`

Clear all cached documents (Admin only)

### GET `/scraper/rate-limit/stats`

Get current user's rate limit statistics

**Response:**

```json
{
  "requests_last_hour": 5,
  "requests_last_day": 25,
  "hourly_limit": 30,
  "daily_limit": 100,
  "hourly_remaining": 25,
  "daily_remaining": 75
}
```

### GET `/scraper/preview/{url}`

Preview cached document sections

---

## 🎨 Frontend Usage

### Access the Dashboard

Navigate to: **`/admin/scraper`**

**Permissions:** Admin roles only (Developer, Ministry Admin, University Admin)

### Workflow

1. **Enter Search Query**

   - Example: "scholarship guidelines 2023"
   - Select source (MoE)
   - Set max PDFs (1-10)

2. **Scrape Documents**

   - Click "Scrape Documents"
   - Wait for processing (5-20 seconds)
   - View results with sections

3. **Preview Sections**

   - Expand document cards
   - View extracted sections
   - Check metadata

4. **Save to Knowledge Base** (Optional)
   - Click "Save to Knowledge Base"
   - Document becomes permanent
   - Available for RAG queries

---

## ⚙️ Configuration

### Rate Limits (Adjustable)

Edit `Agent/scraping/rate_limiter.py`:

```python
rate_limiter = RateLimiter(
    max_requests_per_minute=10,      # Global limit
    max_requests_per_user_per_hour=30,  # Per user/hour
    max_requests_per_user_per_day=100   # Per user/day
)
```

### Cache Settings

Edit `Agent/scraping/scraper_cache.py`:

```python
scraper_cache = ScraperCache(
    ttl_minutes=30,        # Cache lifetime
    max_size_mb=500,       # Max cache size
    max_entries=100        # Max cached documents
)
```

### PDF Processing

Edit `Agent/scraping/pdf_processor.py`:

```python
pdf_processor = PDFProcessor(
    max_size_mb=10,        # Max PDF size
    timeout_seconds=30,    # Download timeout
    use_ocr=True          # Enable OCR fallback
)
```

---

## 🔄 Workflow Diagram

```
User Query
    ↓
Check Rate Limit
    ↓
Check Cache (if not force_refresh)
    ↓ (cache miss)
Scrape MoE Website
    ↓
Extract PDF Links
    ↓
Download PDFs (≤10MB)
    ↓
Extract Text (PyMuPDF/PyPDF2)
    ↓
OCR Fallback (if needed)
    ↓
Extract Sections
    ↓
Store in Cache (30 min TTL)
    ↓
Return Results
    ↓
[Optional] Admin Saves to DB
```

---

## 🧪 Testing

### Backend Tests

```bash
# Test scraper
python -c "from Agent.scraping.moe_scraper import moe_scraper; print(moe_scraper.scrape('scholarship'))"

# Test PDF processor
python -c "from Agent.scraping.pdf_processor import pdf_processor; print(pdf_processor.process_pdf('https://example.com/doc.pdf'))"

# Test cache
python -c "from Agent.scraping.scraper_cache import scraper_cache; print(scraper_cache.get_stats())"
```

### API Tests (cURL)

```bash
# Login
TOKEN=$(curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"password"}' \
  | jq -r '.access_token')

# Scrape documents
curl -X POST http://localhost:8000/scraper/scrape \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"scholarship guidelines","source":"moe","max_pdfs":3}'

# Get cache stats
curl -X GET http://localhost:8000/scraper/cache/stats \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📊 Monitoring

### Database Logs

Query scraper logs:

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
ORDER BY created_at DESC
LIMIT 50;
```

### Cache Statistics

Access via dashboard or API:

- Total cached documents
- Cache size (MB)
- Hit rate (%)
- Evictions count

---

## 🔧 Troubleshooting

### Issue: "Rate limit exceeded"

**Solution:** Wait for the rate limit window to reset (1 hour) or increase limits in `rate_limiter.py`

### Issue: "No PDFs found"

**Possible causes:**

- Query too specific
- MoE website structure changed
- Network issues

**Solution:** Try broader queries or check MoE website manually

### Issue: "PDF too large"

**Solution:** Increase `max_size_mb` in `pdf_processor.py` (default: 10MB)

### Issue: "Could not extract text"

**Possible causes:**

- Scanned PDF without OCR
- Corrupted PDF
- Unsupported format

**Solution:** Enable OCR or manually process the PDF

---

## 🚀 Future Enhancements

### Phase 2 (Planned)

- [ ] Add more sources (UGC, AICTE, etc.)
- [ ] Automatic embedding generation
- [ ] Integration with existing RAG pipeline
- [ ] Scheduled scraping (daily/weekly)
- [ ] Email notifications for new documents
- [ ] Advanced filtering (date range, category)
- [ ] Duplicate detection
- [ ] Document comparison

### Phase 3 (Advanced)

- [ ] Machine learning for relevance scoring
- [ ] Automatic categorization
- [ ] Multi-language support
- [ ] Image extraction from PDFs
- [ ] Table extraction
- [ ] Citation extraction

---

## 📝 Notes

### Performance

- **First scrape:** 10-20 seconds (download + process)
- **Cached scrape:** <1 second
- **Memory usage:** ~50-500 MB (depends on cache size)

### Limitations

- **PDF size:** Max 10 MB (configurable)
- **Rate limits:** 30 req/hour per user
- **Cache TTL:** 30 minutes
- **Sources:** MoE only (expandable)

### Best Practices

1. Use specific queries for better results
2. Enable cache for repeated queries
3. Monitor rate limits
4. Save important documents to knowledge base
5. Clear cache periodically

---

## 🤝 Contributing

To add a new source:

1. Create scraper class in `Agent/scraping/`
2. Implement `scrape()` method
3. Add to `scraper_router.py`
4. Update frontend source dropdown

Example:

```python
# Agent/scraping/ugc_scraper.py
class UGCScraper:
    def scrape(self, query, max_pdfs=10):
        # Implementation
        pass
```

---

## 📞 Support

For issues or questions:

- Check logs: `Agent/agent_logs/`
- Review API docs: `http://localhost:8000/docs`
- Contact: [Your support email]

---

**Version:** 1.0.0  
**Last Updated:** December 8, 2024  
**Status:** ✅ Production Ready
