# ✅ Real-Time Scraper - Deployment Checklist

Use this checklist to ensure proper deployment of the scraper feature.

---

## 📋 Pre-Deployment

### 1. Dependencies

- [ ] Install Python packages:

  ```bash
  pip install beautifulsoup4==4.12.3 requests==2.32.3 PyPDF2==3.0.1
  ```

  Or:

  ```bash
  pip install -r requirements.txt
  ```

- [ ] Verify installations:
  ```bash
  python -c "import bs4, requests, PyPDF2; print('✓ All packages installed')"
  ```

### 2. Database Migration

- [ ] Run migration:

  ```bash
  alembic upgrade head
  ```

- [ ] Verify table created:
  ```sql
  SELECT * FROM scraper_logs LIMIT 1;
  ```

### 3. Configuration Review

- [ ] Check rate limits in `Agent/scraping/rate_limiter.py`
- [ ] Check cache settings in `Agent/scraping/scraper_cache.py`
- [ ] Check PDF limits in `Agent/scraping/pdf_processor.py`

---

## 🧪 Testing

### 1. Backend Tests

- [ ] Run test suite:

  ```bash
  python tests/test_scraper.py
  ```

- [ ] Expected output:
  ```
  Cache: ✓ PASSED
  Rate Limiter: ✓ PASSED
  MoE Scraper: ✓ PASSED
  ```

### 2. API Tests

- [ ] Test login endpoint
- [ ] Test scrape endpoint
- [ ] Test cache stats endpoint
- [ ] Test rate limit endpoint

### 3. Frontend Tests

- [ ] Access `/admin/scraper` (should load)
- [ ] Submit test query
- [ ] View results
- [ ] Check cache stats
- [ ] Test save to KB (optional)

---

## 🚀 Deployment

### 1. Backend Deployment

- [ ] Stop backend server
- [ ] Pull latest code
- [ ] Install dependencies
- [ ] Run migrations
- [ ] Start backend:
  ```bash
  uvicorn backend.main:app --host 0.0.0.0 --port 8000
  ```

### 2. Frontend Deployment

- [ ] Pull latest code
- [ ] Install dependencies (if needed):
  ```bash
  cd frontend && npm install
  ```
- [ ] Build production:
  ```bash
  npm run build
  ```
- [ ] Deploy `dist/` folder

### 3. Verify Deployment

- [ ] Backend health check: `http://your-domain:8000/health`
- [ ] API docs accessible: `http://your-domain:8000/docs`
- [ ] Frontend loads: `http://your-domain/admin/scraper`
- [ ] Scraper endpoint in API docs

---

## 🔒 Security Checklist

### 1. Access Control

- [ ] Only admin roles can access scraper
- [ ] Rate limits are enforced
- [ ] Authentication required for all endpoints

### 2. Data Security

- [ ] HTTPS enabled (production)
- [ ] CORS configured correctly
- [ ] No sensitive data in logs
- [ ] Cache auto-expires (30 min)

### 3. Error Handling

- [ ] Graceful error messages
- [ ] No stack traces exposed to users
- [ ] Errors logged properly

---

## 📊 Monitoring Setup

### 1. Logging

- [ ] Check `Agent/agent_logs/` directory exists
- [ ] Verify scraper logs are being written
- [ ] Set up log rotation (if needed)

### 2. Database Monitoring

- [ ] Monitor `scraper_logs` table growth
- [ ] Set up alerts for errors
- [ ] Track scraping frequency

### 3. Performance Monitoring

- [ ] Monitor cache hit rate
- [ ] Track processing times
- [ ] Monitor rate limit usage

---

## 📚 Documentation

### 1. User Documentation

- [ ] Share `SCRAPER_QUICK_START.md` with admins
- [ ] Create internal wiki page (optional)
- [ ] Record demo video (optional)

### 2. Developer Documentation

- [ ] Review `REAL_TIME_SCRAPER_IMPLEMENTATION.md`
- [ ] Update API documentation
- [ ] Document any custom configurations

### 3. Support Documentation

- [ ] Create troubleshooting guide
- [ ] Document common issues
- [ ] Set up support channel

---

## 🎯 Post-Deployment

### 1. Initial Testing (Production)

- [ ] Login as admin
- [ ] Run test scrape query
- [ ] Verify results
- [ ] Check cache stats
- [ ] Test save to KB

### 2. User Training

- [ ] Train admin users
- [ ] Demonstrate features
- [ ] Share documentation
- [ ] Answer questions

### 3. Monitoring (First Week)

- [ ] Monitor error rates
- [ ] Check performance metrics
- [ ] Review user feedback
- [ ] Adjust rate limits if needed

---

## 🔧 Configuration Tuning

### 1. Rate Limits

Based on usage, adjust in `rate_limiter.py`:

```python
rate_limiter = RateLimiter(
    max_requests_per_minute=10,      # Adjust based on load
    max_requests_per_user_per_hour=30,  # Adjust based on usage
    max_requests_per_user_per_day=100   # Adjust based on needs
)
```

### 2. Cache Settings

Based on memory, adjust in `scraper_cache.py`:

```python
scraper_cache = ScraperCache(
    ttl_minutes=30,        # Increase for longer cache
    max_size_mb=500,       # Adjust based on available RAM
    max_entries=100        # Adjust based on usage
)
```

### 3. PDF Processing

Based on needs, adjust in `pdf_processor.py`:

```python
pdf_processor = PDFProcessor(
    max_size_mb=10,        # Increase for larger PDFs
    timeout_seconds=30,    # Increase for slow networks
    use_ocr=True          # Disable if not needed
)
```

---

## 🐛 Troubleshooting

### Common Issues

#### "Module not found"

- [ ] Run: `pip install -r requirements.txt`

#### "Table does not exist"

- [ ] Run: `alembic upgrade head`

#### "Permission denied"

- [ ] Verify user has admin role
- [ ] Check authentication token

#### "Rate limit exceeded"

- [ ] Wait for rate limit window
- [ ] Or increase limits in config

#### "No PDFs found"

- [ ] Try broader queries
- [ ] Check MoE website accessibility
- [ ] Verify network connectivity

---

## 📈 Success Metrics

### Week 1

- [ ] Zero critical errors
- [ ] > 80% cache hit rate
- [ ] <20s average processing time
- [ ] Positive user feedback

### Month 1

- [ ] 100+ successful scrapes
- [ ] <5% error rate
- [ ] Users trained
- [ ] Documentation complete

---

## 🎉 Launch Checklist

### Final Checks

- [ ] All tests passing
- [ ] Documentation complete
- [ ] Users trained
- [ ] Monitoring active
- [ ] Support ready

### Go Live

- [ ] Announce to users
- [ ] Monitor closely (first 24h)
- [ ] Collect feedback
- [ ] Iterate based on usage

---

## 📞 Support Contacts

### Technical Issues

- Backend: [Developer contact]
- Frontend: [Developer contact]
- Database: [DBA contact]

### User Support

- Admin support: [Support email]
- Documentation: See `SCRAPER_QUICK_START.md`
- API docs: http://your-domain:8000/docs

---

## ✅ Sign-Off

- [ ] Backend deployed and tested
- [ ] Frontend deployed and tested
- [ ] Database migrated
- [ ] Documentation complete
- [ ] Users trained
- [ ] Monitoring active
- [ ] Support ready

**Deployed by:** ******\_\_\_******  
**Date:** ******\_\_\_******  
**Version:** 1.0.0

---

**Status:** Ready for Production 🚀
