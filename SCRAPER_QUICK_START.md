# 🚀 Real-Time Scraper - Quick Start Guide

Get the scraper up and running in 5 minutes!

---

## ⚡ Quick Setup

### 1. Install Dependencies

```bash
pip install beautifulsoup4==4.12.3 requests==2.32.3 PyPDF2==3.0.1
```

Or install all requirements:

```bash
pip install -r requirements.txt
```

### 2. Run Database Migration

```bash
alembic upgrade head
```

This creates the `scraper_logs` table.

### 3. Restart Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access Dashboard

Navigate to: **http://localhost:5173/admin/scraper**

Login with admin credentials (Developer, Ministry Admin, or University Admin)

---

## 🎯 First Scrape

### Step 1: Enter Query

In the scraper dashboard:

- Query: `scholarship guidelines`
- Source: `Ministry of Education`
- Max PDFs: `5`

### Step 2: Click "Scrape Documents"

Wait 10-20 seconds for results.

### Step 3: View Results

- See extracted PDFs
- Expand to view sections
- Check metadata (pages, size, processing time)

### Step 4: Save to Knowledge Base (Optional)

Click "Save to Knowledge Base" to permanently store the document.

---

## 📊 Check Cache Stats

View cache statistics in the dashboard:

- Cached documents count
- Cache size (MB)
- Hit rate (%)
- TTL (30 minutes)

---

## 🧪 Test Backend (Optional)

```bash
python tests/test_scraper.py
```

This tests:

- ✓ Cache functionality
- ✓ Rate limiter
- ✓ MoE scraper

---

## 🔧 Configuration

### Adjust Rate Limits

Edit `Agent/scraping/rate_limiter.py`:

```python
rate_limiter = RateLimiter(
    max_requests_per_minute=10,
    max_requests_per_user_per_hour=30,
    max_requests_per_user_per_day=100
)
```

### Adjust Cache Settings

Edit `Agent/scraping/scraper_cache.py`:

```python
scraper_cache = ScraperCache(
    ttl_minutes=30,      # Cache lifetime
    max_size_mb=500,     # Max cache size
    max_entries=100      # Max documents
)
```

---

## 📡 API Testing (cURL)

### Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"password"}'
```

Copy the `access_token` from response.

### Scrape Documents

```bash
curl -X POST http://localhost:8000/scraper/scrape \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "scholarship guidelines",
    "source": "moe",
    "max_pdfs": 3
  }'
```

### Get Cache Stats

```bash
curl -X GET http://localhost:8000/scraper/cache/stats \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## ❓ Troubleshooting

### "Rate limit exceeded"

**Solution:** Wait 1 hour or increase limits in config.

### "No PDFs found"

**Solution:** Try broader queries like "scholarship" or "policy".

### "Module not found"

**Solution:** Install missing packages:

```bash
pip install beautifulsoup4 requests PyPDF2
```

### "Permission denied"

**Solution:** Login with admin account (not student/document officer).

---

## 📚 Next Steps

1. ✅ Read full documentation: `REAL_TIME_SCRAPER_IMPLEMENTATION.md`
2. ✅ Explore API docs: `http://localhost:8000/docs`
3. ✅ Add more sources (UGC, AICTE, etc.)
4. ✅ Integrate with RAG pipeline
5. ✅ Set up scheduled scraping

---

## 🎉 You're Ready!

The scraper is now fully functional. Start scraping government documents on-demand!

**Dashboard:** http://localhost:5173/admin/scraper  
**API Docs:** http://localhost:8000/docs  
**Support:** Check `REAL_TIME_SCRAPER_IMPLEMENTATION.md`

---

**Happy Scraping! 🚀**
