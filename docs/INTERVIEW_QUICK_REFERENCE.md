# 🚀 BEACON Platform - Quick Interview Reference

## 30-Second Elevator Pitch

"BEACON is an AI-powered document management platform for India's Ministry of Education. It automatically scrapes government websites, uses a lazy RAG system for intelligent search, and implements role-based access control. Key innovations: on-demand embedding (80% compute savings), document families for version tracking, and multilingual support for 100+ languages. Built with FastAPI, React, PostgreSQL+pgvector, managing 1,779+ documents."

---

## Key Numbers to Remember

- **1,779+** documents currently managed
- **100+** languages supported (BGE-M3 embeddings)
- **6** user roles (developer → ministry admin → university admin → document officer → student → public viewer)
- **95%+** scraping accuracy
- **33.5%** duplicates caught by deduplication
- **80%** compute savings with lazy RAG
- **4-7 seconds** query time (cached)
- **12-19 seconds** first query (with embedding)
- **14,400** Gemini API requests/day quota
- **200** OpenRouter requests/day quota
- **1024** embedding dimensions (BGE-M3)
- **3 levels** of deduplication (URL, content hash, normalized URL)

---

## Core Technologies (Be Ready to Explain Why)

### Backend

- **FastAPI**: Async, type-safe, auto-docs (vs Flask/Django)
- **PostgreSQL**: ACID, joins, pgvector (vs MongoDB/MySQL)
- **SQLAlchemy**: ORM for security, productivity (vs raw SQL)
- **Alembic**: Database migrations, version control
- **JWT**: Stateless auth, scalable (vs sessions)
- **bcrypt**: Password hashing, slow by design (vs SHA256)

### Frontend

- **React 19**: Virtual DOM, large ecosystem (vs Vue/Angular)
- **Vite**: 10x faster than CRA, modern build tool
- **Zustand**: 1/10th Redux code, no boilerplate
- **TailwindCSS**: Utility-first, small bundle (vs Bootstrap)
- **shadcn/ui**: Copy components, full control (vs Material-UI)
- **Axios**: Interceptors, better error handling (vs fetch)

### AI/ML

- **BGE-M3**: Multilingual, 1024-dim, free (vs OpenAI embeddings)
- **Google Gemini**: Free tier, multilingual (vs GPT-4)
- **Llama 3.3 70B**: Large context (128K), free via OpenRouter
- **pgvector**: Integrated with PostgreSQL (vs Pinecone/FAISS)

### Storage

- **Supabase**: S3-compatible, free tier, CDN
- **PostgreSQL**: Metadata + embeddings in one place

---

## Top 3 Innovations (Your Unique Selling Points)

### 1. Lazy RAG System

**Problem**: Traditional RAG embeds all documents upfront (5-10 min each)
**Solution**: Embed on-demand

- Upload: 5s (metadata only)
- First search: 12-19s (embed top 3)
- Subsequent: 4-7s (cached)
  **Impact**: 80% compute savings, instant uploads

### 2. Document Families

**Problem**: Duplicate documents in search results, no version tracking
**Solution**: Automatic grouping and versioning

- Groups related docs (NEP 2020 v1, v2, v3)
- Tracks superseded versions
- 33.5% duplicates caught
  **Impact**: Better search accuracy, cleaner results

### 3. Role-Based RAG

**Problem**: Traditional RAG doesn't filter by user permissions
**Solution**: Denormalize visibility in embeddings table

- SQL WHERE clauses during vector search
- No post-processing overhead
- Security at vector level
  **Impact**: Secure multi-tenant RAG system

---

## Architecture in 3 Sentences

1. **Frontend (React)** sends requests to **Backend (FastAPI)** which validates JWT tokens and enforces role-based access control.
2. **Backend** orchestrates **AI agents** (web scraping, metadata extraction, RAG) which use **Google Gemini** for metadata and **Llama 3.3** for chat.
3. **PostgreSQL** stores documents, metadata, and embeddings (pgvector), while **Supabase S3** stores actual files.

---

## Data Flow (User Query)

1. User asks question → React → FastAPI
2. FastAPI validates JWT → extracts user role
3. RAG agent checks for unembed docs
4. If unembed: rank by metadata (BM25) → embed top 3 (BGE-M3)
5. Vector search with role filters (pgvector)
6. Rerank results (LLM)
7. Generate answer with citations (Llama 3.3)
8. Return to user with confidence score

---

## Database Schema (Key Tables)

### users

- id, email, password_hash, role, institution_id
- approved (admin approval), email_verified (email verification)
- **Why two flags?** Two-step registration for security

### documents

- id, filename, s3_url, extracted_text
- document_family_id, version_number, is_latest_version
- visibility_level, institution_id, approval_status
- content_hash (SHA256 for deduplication)

### document_embeddings

- id, document_id, chunk_index, chunk_text
- embedding (VECTOR(1024))
- visibility_level, institution_id, approval_status (denormalized)
- **Why denormalize?** Performance (avoid joins during vector search)

### document_families

- id, canonical_title, category, ministry
- family_centroid_embedding (average of all doc embeddings)

---

## Security Measures (Be Ready to Explain)

1. **SQL Injection**: SQLAlchemy ORM (parameterized queries)
2. **XSS**: React auto-escapes, ReactMarkdown sanitizes
3. **CSRF**: JWT in header (not cookies)
4. **Password**: bcrypt hashing (slow by design)
5. **Auth**: JWT with 24h expiry
6. **Rate Limiting**: 5 login attempts/minute
7. **CORS**: Specific origins only
8. **Audit Logs**: All actions tracked
9. **Soft Deletes**: Preserve audit trail
10. **Role-Based Access**: Enforced at database level

---

## Performance Optimizations

1. **Lazy Embedding**: Embed on-demand (80% savings)
2. **HNSW Index**: Fast approximate vector search
3. **Composite Indexes**: (visibility_level, institution_id)
4. **Partial Indexes**: Only approved documents
5. **Batch Processing**: Embed multiple docs at once
6. **Connection Pooling**: NullPool for Supabase
7. **Caching**: LRU cache for frequent queries
8. **GZip Compression**: Faster API responses
9. **Denormalization**: Copy visibility to embeddings
10. **Async**: FastAPI async for concurrent requests

---

## Challenges & Solutions

### Challenge 1: Multi-machine RAG

**Problem**: FAISS stores embeddings in local files
**Solution**: Use pgvector (PostgreSQL extension)
**Result**: Embeddings in database, works across machines

### Challenge 2: Slow document uploads

**Problem**: Embedding takes 5-10 minutes per document
**Solution**: Lazy RAG (embed on-demand)
**Result**: 5-second uploads, embed only when needed

### Challenge 3: Duplicate documents

**Problem**: Same document scraped multiple times
**Solution**: 3-level deduplication (URL, hash, normalized)
**Result**: 33.5% duplicates caught

### Challenge 4: Role-based RAG

**Problem**: Traditional RAG doesn't filter by permissions
**Solution**: Denormalize visibility in embeddings
**Result**: Secure multi-tenant system

### Challenge 5: Metadata extraction

**Problem**: Manual metadata entry is slow
**Solution**: AI extraction with Gemini
**Result**: Automatic metadata for all documents

---

## Scalability Plan (If Asked)

### Current Scale

- 1,779 documents
- 10K users (estimated)
- Single server (Render free tier)

### 100K Documents

- HNSW index (already implemented)
- Quantization (1024-dim → 256-dim)
- Read replicas for database

### 1M Documents

- Separate vector DB (Pinecone/Weaviate)
- Sharding by institution
- Microservices architecture
- CDN for static files

### 10M Documents

- Distributed vector search
- Kafka for event streaming
- Kubernetes for orchestration
- Multi-region deployment

---

## Common Interview Questions (Quick Answers)

**Q: Why this tech stack?**
A: FastAPI (async, fast), PostgreSQL (ACID, pgvector), React (ecosystem), BGE-M3 (multilingual), Gemini (free tier)

**Q: Biggest challenge?**
A: Role-based RAG - solved by denormalizing visibility in embeddings table

**Q: How do you handle duplicates?**
A: 3-level deduplication: URL match, content hash, normalized URL

**Q: Why lazy RAG?**
A: 80% compute savings, instant uploads, embed only what's needed

**Q: How do you ensure security?**
A: JWT auth, bcrypt passwords, role-based access at DB level, audit logs, soft deletes

**Q: How do you scale?**
A: HNSW index, quantization, read replicas, sharding, separate vector DB

**Q: Why pgvector over Pinecone?**
A: Simpler (one database), free, ACID transactions, SQL filtering

**Q: How do you prevent hallucinations?**
A: Low temperature (0.1), require citations, confidence scores, context-only answers

**Q: What if LLM is down?**
A: Fallback to keyword search (BM25), show cached results, error handling

**Q: How do you handle multiple languages?**
A: BGE-M3 multilingual embeddings, same vector space for all languages

---

## Weaknesses (Be Honest, Show Improvement Mindset)

### Current Limitations

1. **No streaming responses**: LLM response takes 3-5s (could stream)
2. **No refresh tokens**: JWT expires after 24h (could implement refresh)
3. **No real-time updates**: Polling every 30s (could use WebSockets)
4. **No distributed tracing**: Hard to debug across services (could add OpenTelemetry)
5. **No A/B testing**: Can't test different RAG strategies (could add feature flags)

### How I'd Improve

1. **Streaming**: Implement Server-Sent Events for LLM responses
2. **Refresh Tokens**: Add refresh token with 7-day expiry
3. **WebSockets**: Real-time notifications and chat updates
4. **Monitoring**: Add Prometheus + Grafana for metrics
5. **Testing**: Add property-based testing with Hypothesis
6. **CI/CD**: GitHub Actions for automated testing and deployment
7. **Load Testing**: Use Locust to test under load
8. **Caching**: Redis for session storage and query caching
9. **CDN**: CloudFlare for static assets
10. **Backup**: Automated daily backups to S3

---

## Behavioral Questions (STAR Method)

### "Tell me about a time you faced a technical challenge"

**Situation**: Building RAG system, traditional approach required embedding all documents upfront (5-10 min each)

**Task**: Make document uploads instant while maintaining search quality

**Action**:

1. Researched lazy evaluation patterns
2. Designed metadata-first ranking system (BM25)
3. Implemented on-demand embedding for top matches
4. Tested with 100 documents, measured performance

**Result**:

- Upload time: 5-10 min → 5 seconds (99% improvement)
- First search: 12-19 seconds (acceptable)
- Subsequent: 4-7 seconds (cached)
- 80% compute savings

**Learning**: Sometimes the best optimization is doing less work, not doing work faster

---

### "Tell me about a time you had to make a trade-off"

**Situation**: Needed to implement role-based access control in RAG system

**Task**: Balance security vs performance

**Options**:

1. Post-processing: Filter after vector search (simple but slow)
2. Separate indexes: One per role (fast but complex)
3. Denormalization: Copy visibility to embeddings (balanced)

**Action**: Chose denormalization

- Copied visibility_level, institution_id to embeddings table
- Added SQL WHERE clauses during vector search
- Tested with 1000 documents across 3 roles

**Result**:

- Security: ✅ Enforced at vector level
- Performance: ✅ No post-processing overhead
- Trade-off: ❌ Data duplication (acceptable)

**Learning**: Sometimes denormalization is the right choice for read-heavy workloads

---

## Final Tips for Interview

### Do's

✅ Start with high-level overview, then dive into details
✅ Use specific numbers (1,779 documents, 80% savings)
✅ Explain "why" not just "what"
✅ Mention trade-offs and alternatives considered
✅ Show improvement mindset (weaknesses + how to fix)
✅ Use diagrams if whiteboard available
✅ Ask clarifying questions before answering

### Don'ts

❌ Don't memorize answers word-for-word
❌ Don't claim to know everything
❌ Don't bash other technologies
❌ Don't skip the "why" behind decisions
❌ Don't ignore trade-offs
❌ Don't be defensive about weaknesses

### If You Don't Know

"I haven't implemented that yet, but here's how I'd approach it..."
"That's a great question. Let me think through it..."
"I'm not familiar with that specific technology, but I know similar concepts..."

---

## Resources to Review Before Interview

### Your Project

- README.md (project overview)
- COMPLETE_SYSTEM_ARCHITECTURE.md (detailed architecture)
- requirements.txt (dependencies)
- backend/main.py (API structure)
- Agent/rag_agent/react_agent.py (RAG implementation)

### Key Concepts

- RAG (Retrieval-Augmented Generation)
- Vector embeddings and similarity search
- JWT authentication
- Role-based access control (RBAC)
- Database normalization vs denormalization
- Async programming in Python
- React hooks and state management

### Practice

- Draw architecture diagram from memory
- Explain data flow for user query
- Walk through database schema
- Discuss trade-offs for each technology choice

---

**Good luck with your interview! You've built something impressive. Be confident, be honest, and show your passion for the project.**
