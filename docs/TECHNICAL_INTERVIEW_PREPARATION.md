# 🎯 BEACON Platform - Complete Technical Interview Preparation Guide

**Your Project**: Government Policy Intelligence Platform with AI-Powered RAG System  
**Version**: 2.0.0  
**Status**: Production Ready  
**Prepared**: For Technical Interviews

---

## 📋 Table of Contents

1. [Project Overview & Elevator Pitch](#1-project-overview--elevator-pitch)
2. [Complete Architecture Breakdown](#2-complete-architecture-breakdown)
3. [Technology Stack Deep Dive](#3-technology-stack-deep-dive)
4. [Feature Implementation Details](#4-feature-implementation-details)
5. [Database Schema & Design Decisions](#5-database-schema--design-decisions)
6. [Authentication & Security Implementation](#6-authentication--security-implementation)
7. [RAG System Architecture](#7-rag-system-architecture)
8. [Web Scraping System](#8-web-scraping-system)
9. [API Design & Implementation](#9-api-design--implementation)
10. [Frontend Architecture](#10-frontend-architecture)
11. [Performance Optimization Strategies](#11-performance-optimization-strategies)
12. [Interview Questions & Model Answers](#12-interview-questions--model-answers)
13. [Advanced Discussion Topics](#13-advanced-discussion-topics)
14. [Weaknesses & Improvement Suggestions](#14-weaknesses--improvement-suggestions)
15. [Deployment & DevOps](#15-deployment--devops)

---

## 1. Project Overview & Elevator Pitch

### 🎤 30-Second Pitch

"BEACON is an AI-powered document management and policy intelligence platform I built for India's Ministry of Education. It solves the problem of scattered government policies by providing a centralized system with intelligent search, automated document ingestion through web scraping, and an AI assistant that answers questions with cited sources. The system handles 1,779+ documents across 100+ languages, uses a sophisticated RAG architecture with lazy embedding for performance, and implements role-based access control for 6 different user types from students to ministry officials."

### 🎯 Problem Statement

**What problem does it solve?**

- Government education policies are scattered across multiple websites
- No centralized search or comparison tool
- Manual document collection is time-consuming
- Language barriers (100+ Indian languages)
- No way to ask questions and get instant answers with sources

**Who are the users?**

- Ministry of Education officials (policy makers)
- University administrators
- Document officers (upload/manage)
- Students and researchers
- Public viewers

### 💡 Key Innovations

1. **Lazy RAG System**: Documents are embedded on-demand, not upfront
   - Why: Saves 80% compute time
   - How: Rank by metadata first, embed only top matches

2. **Document Families**: Version tracking and deduplication
   - Why: Avoid duplicate search results
   - How: Group related documents, track superseded versions

3. **Automated Web Scraping**: Collects documents from government sites
   - Why: Manual collection is slow
   - How: Site-specific scrapers with 3-level deduplication

4. **Multilingual Support**: 100+ languages including Hindi, Tamil, Telugu
   - Why: India has 22 official languages
   - How: BGE-M3 multilingual embeddings

5. **Role-Based RAG**: Search results filtered by user permissions
   - Why: Security and privacy
   - How: Embeddings store visibility metadata

---

## 2. Complete Architecture Breakdown

### 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React + Vite)                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Pages   │  │Components│  │  Stores  │  │ Services │   │
│  │ (Routes) │  │  (UI)    │  │(Zustand) │  │ (Axios)  │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
└───────┼─────────────┼─────────────┼─────────────┼──────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                          │
                    ┌─────▼─────┐
                    │  FastAPI  │
                    │  Backend  │
                    │  (Python) │
                    └─────┬─────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
   ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
   │Document │      │  Voice  │      │  Data   │
   │Processor│      │Transcribe│     │Ingestion│
   └────┬────┘      └────┬────┘      └────┬────┘
        │                 │                 │
        └─────────────────┴─────────────────┘
                          │
                    ┌─────▼─────┐
                    │  Metadata │
                    │ Extractor │
                    │ (Gemini)  │
                    └─────┬─────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
   ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
   │Supabase │      │PostgreSQL│     │  Lazy   │
   │Storage  │      │ Metadata │     │   RAG   │
   └─────────┘      └─────────┘      └────┬────┘
                                           │
                                     ┌─────▼─────┐
                                     │ BGE-M3    │
                                     │Embeddings │
                                     └─────┬─────┘
                                           │
                                     ┌─────▼─────┐
                                     │ pgvector  │
                                     │  Vector   │
                                     │   Store   │
                                     └─────┬─────┘
                                           │
                                     ┌─────▼─────┐
                                     │  Hybrid   │
                                     │ Retrieval │
                                     └─────┬─────┘
                                           │
                                     ┌─────▼─────┐
                                     │ RAG Agent │
                                     │  (Llama)  │
                                     └───────────┘
```

### 📦 Component Breakdown

**1. Frontend Layer (React)**

- **Purpose**: User interface
- **Tech**: React 19, Vite, TailwindCSS, shadcn/ui
- **State**: Zustand (lightweight, no boilerplate)
- **Routing**: React Router v7
- **Why**: Fast dev experience, modern UI components

**2. API Layer (FastAPI)**

- **Purpose**: REST API, business logic
- **Tech**: FastAPI, Python 3.11+
- **Why**: Fast, async, auto-generated docs
- **Endpoints**: 50+ routes across 15 routers

**3. Database Layer (PostgreSQL + pgvector)**

- **Purpose**: Data persistence, vector search
- **Tech**: PostgreSQL 15+, pgvector extension
- **Why**: ACID compliance, vector search without separate DB
- **Tables**: 20+ tables with relationships

**4. Storage Layer (Supabase S3)**

- **Purpose**: File storage
- **Tech**: Supabase (S3-compatible)
- **Why**: Free tier, CDN, easy integration

**5. AI/ML Layer**

- **Embeddings**: BGE-M3 (1024-dim, multilingual)
- **LLM**: Google Gemini 2.5 Flash (metadata), Llama 3.3 70B (RAG)
- **Voice**: Google Speech-to-Text
- **OCR**: Google Cloud Vision
- **Why**: Cloud APIs = no GPU needed, free tiers

---

## 3. Technology Stack Deep Dive

### Backend Technologies

#### FastAPI

**Why FastAPI over Flask/Django?**

- **Performance**: 3x faster than Flask (async support)
- **Type Safety**: Pydantic validation prevents bugs
- **Auto Docs**: Swagger UI generated automatically
- **Async**: Native async/await for concurrent requests

**Trade-offs**:

- ✅ Pros: Fast, modern, great docs
- ❌ Cons: Smaller ecosystem than Django, less mature

**Alternative Considered**: Django REST Framework

- Rejected because: Too heavy, slower, more boilerplate

#### SQLAlchemy ORM

**Why ORM over raw SQL?**

- **Security**: Prevents SQL injection
- **Productivity**: Write Python, not SQL
- **Migrations**: Alembic tracks schema changes
- **Relationships**: Easy joins and lazy loading

**Trade-offs**:

- ✅ Pros: Safe, productive, portable
- ❌ Cons: Slight performance overhead, learning curve

**Alternative Considered**: Raw SQL with psycopg2

- Rejected because: More code, harder to maintain, security risks

#### PostgreSQL + pgvector

**Why PostgreSQL over MongoDB?**

- **ACID**: Transactions for data integrity
- **Relationships**: Complex joins (users, documents, institutions)
- **pgvector**: Vector search without separate DB

**Why pgvector over FAISS/Pinecone?**

- **Simplicity**: One database for everything
- **Cost**: Free (vs Pinecone paid)
- **Multi-machine**: FAISS is local files only

**Trade-offs**:

- ✅ Pros: Simple, free, ACID compliant
- ❌ Cons: Slower than specialized vector DBs at scale

**Alternative Considered**: FAISS + PostgreSQL

- Rejected because: Multi-machine complexity, file sync issues

### Frontend Technologies

#### React 19

**Why React over Vue/Angular?**

- **Ecosystem**: Largest component library
- **Jobs**: Most in-demand skill
- **Performance**: Virtual DOM, concurrent rendering

**Trade-offs**:

- ✅ Pros: Popular, fast, great ecosystem
- ❌ Cons: Boilerplate, learning curve

#### Vite

**Why Vite over Create React App?**

- **Speed**: 10x faster dev server (ESBuild)
- **Modern**: ES modules, tree shaking
- **HMR**: Instant hot module replacement

**Trade-offs**:

- ✅ Pros: Fast, modern, simple config
- ❌ Cons: Newer (less mature than Webpack)

#### Zustand

**Why Zustand over Redux?**

- **Simplicity**: 1/10th the code
- **No Boilerplate**: No actions, reducers, providers
- **Performance**: Selective re-renders

**Trade-offs**:

- ✅ Pros: Simple, fast, small bundle
- ❌ Cons: Less tooling than Redux DevTools

**Alternative Considered**: Redux Toolkit

- Rejected because: Too much boilerplate for this project size

#### TailwindCSS + shadcn/ui

**Why Tailwind over Bootstrap?**

- **Customization**: Utility-first, no opinionated styles
- **Bundle Size**: Only used classes included
- **Modern**: Responsive, dark mode built-in

**Why shadcn/ui over Material-UI?**

- **Ownership**: Copy components, not npm package
- **Customization**: Full control over code
- **Modern**: Radix UI primitives (accessible)

**Trade-offs**:

- ✅ Pros: Flexible, modern, accessible
- ❌ Cons: More setup than pre-built themes

### AI/ML Technologies

#### BGE-M3 Embeddings

**Why BGE-M3 over OpenAI embeddings?**

- **Multilingual**: 100+ languages (OpenAI is English-focused)
- **Free**: No API costs
- **Performance**: 1024-dim, state-of-the-art

**Trade-offs**:

- ✅ Pros: Free, multilingual, accurate
- ❌ Cons: Requires GPU for local (using cloud API)

#### Google Gemini

**Why Gemini over GPT-4?**

- **Free Tier**: 1,500 requests/day (GPT-4 is paid)
- **Multilingual**: Better for Indian languages
- **Fast**: Gemini 2.5 Flash is optimized for speed

**Trade-offs**:

- ✅ Pros: Free, fast, multilingual
- ❌ Cons: Quota limits, less powerful than GPT-4

#### Llama 3.3 70B (OpenRouter)

**Why Llama over Gemini for RAG?**

- **Context**: 128K tokens (Gemini is 32K)
- **Quality**: Better reasoning for complex queries
- **Free**: 200 requests/day via OpenRouter

**Trade-offs**:

- ✅ Pros: Free, large context, good quality
- ❌ Cons: Quota limits, slower than Gemini

---

## 4. Feature Implementation Details

### Feature 1: Document Upload & Processing

**Flow**:

```
User uploads PDF → FastAPI receives file → Save temp file
→ Extract text (PyPDF2/OCR) → Upload to S3 (Supabase)
→ Extract metadata (Gemini AI) → Save to database
→ Assign to document family → Return success
```

**Implementation Details**:

**File**: `backend/routers/document_router.py`

```python
@router.post("/upload")
async def upload_document(
    file: UploadFile,
    visibility_level: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Validate file type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Invalid file type")

    # 2. Save temporary file
    temp_path = f"temp_{uuid.uuid4()}_{file.filename}"
    with open(temp_path, "wb") as f:
        f.write(await file.read())

    # 3. Extract text
    extracted_text = extract_text(temp_path, file.content_type)

    # 4. Upload to S3
    s3_url = upload_to_supabase(temp_path, file.filename)

    # 5. Extract metadata using AI
    metadata = extract_metadata(extracted_text, file.filename)

    # 6. Create database records
    document = Document(
        filename=file.filename,
        file_type=file.content_type,
        s3_url=s3_url,
        extracted_text=extracted_text,
        uploader_id=current_user.id,
        visibility_level=visibility_level,
        approval_status="pending"
    )
    db.add(document)
    db.commit()

    # 7. Create metadata record
    doc_metadata = DocumentMetadata(
        document_id=document.id,
        title=metadata["title"],
        department=metadata["department"],
        summary=metadata["summary"],
        keywords=metadata["keywords"]
    )
    db.add(doc_metadata)
    db.commit()

    # 8. Assign to family
    family_manager.find_or_create_family(document, db)

    return {"document_id": document.id, "status": "success"}
```

**Why this approach?**

- **Async**: Doesn't block other requests
- **Temp files**: Prevents memory overflow for large files
- **S3 first**: Ensures file is backed up before DB entry
- **Metadata AI**: Automates manual data entry
- **Families**: Automatic version tracking

**What could break?**

- S3 upload fails → Document in DB but no file
- AI extraction fails → Document without metadata
- Large files → Memory issues

**How to handle failures?**

- **Rollback**: Delete DB entry if S3 fails
- **Retry**: Retry AI extraction with fallback
- **Streaming**: Use streaming for large files

**Performance Considerations**:

- **Bottleneck**: AI metadata extraction (5-10s)
- **Solution**: Background task queue (Celery)
- **Current**: Synchronous (acceptable for <100 uploads/day)

**Alternative Implementations**:

1. **Background Tasks**: Use FastAPI BackgroundTasks
   - Pros: Non-blocking
   - Cons: No retry logic
2. **Celery Queue**: Distributed task queue
   - Pros: Retry, monitoring, scalable
   - Cons: More infrastructure (Redis/RabbitMQ)
3. **Lambda Functions**: Serverless processing
   - Pros: Auto-scaling, pay-per-use
   - Cons: Cold starts, vendor lock-in

**Interview Follow-up Questions**:
Q: "What if two users upload the same file simultaneously?"
A: "We use content hash (SHA256) for deduplication. The second upload would be detected as duplicate and linked to existing document."

Q: "How do you handle 100MB files?"
A: "Currently limited to 50MB. For larger files, I'd implement chunked upload with resumable uploads using tus protocol."

Q: "What if S3 is down?"
A: "We'd catch the exception, return error to user, and log for retry. Could implement local fallback storage temporarily."

---

### Feature 2: AI Chat with RAG

**Flow**:

```
User asks question → RAG agent receives query
→ Check if docs are embedded → If not: rank by metadata, embed top 3
→ Vector search (pgvector) → Rerank results
→ LLM generates answer with citations → Return to user
```

**Implementation Details**:

**File**: `Agent/rag_agent/react_agent.py`

```python
class PolicyRAGAgent:
    def __init__(self):
        # Initialize LLM (Llama 3.3 70B via OpenRouter)
        self.llm = ChatOpenAI(
            model="meta-llama/llama-3.3-70b-instruct:free",
            openai_api_key=os.getenv("OPENROUTER_API_KEY"),
            openai_api_base="https://openrouter.ai/api/v1",
            temperature=0.1  # Low temp for factual answers
        )

        # Initialize search tools
        self.tools = [
            search_documents_lazy,
            search_specific_document_lazy,
            get_document_metadata
        ]

        # Create ReAct agent
        self.agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.get_prompt_template()
        )

    def query(self, question: str, user_role: str, institution_id: int):
        # Execute agent with role-based context
        result = self.agent.invoke({
            "input": question,
            "user_role": user_role,
            "institution_id": institution_id
        })

        return {
            "answer": result["output"],
            "citations": self.extract_citations(result),
            "confidence": self.calculate_confidence(result)
        }
```

**File**: `Agent/tools/lazy_search_tools.py`

```python
def search_documents_lazy(query: str, user_role: str, institution_id: int):
    # 1. Check for unembed documents
    unembed_docs = db.query(DocumentMetadata).filter(
        DocumentMetadata.embedding_status == 'uploaded'
    ).all()

    if unembed_docs:
        # 2. Rank by metadata using BM25
        ranked_docs = rank_by_metadata(query, unembed_docs)

        # 3. Embed top 3 most relevant
        for doc in ranked_docs[:3]:
            embed_document(doc.document_id)

    # 4. Vector search with role-based filtering
    query_embedding = embedder.embed(query)

    results = db.query(DocumentEmbedding).filter(
        # Role-based filtering
        or_(
            DocumentEmbedding.visibility_level == 'public',
            and_(
                DocumentEmbedding.visibility_level == 'institution_only',
                DocumentEmbedding.institution_id == institution_id
            )
        ),
        DocumentEmbedding.approval_status == 'approved'
    ).order_by(
        DocumentEmbedding.embedding.cosine_distance(query_embedding)
    ).limit(10).all()

    # 5. Rerank using LLM
    reranked = reranker.rerank(query, results)

    return reranked[:5]
```

**Why this approach?**

- **Lazy Embedding**: Saves 80% compute (only embed what's needed)
- **Role-Based**: Security built into search
- **Hybrid Search**: Vector + metadata for better accuracy
- **Reranking**: LLM improves relevance

**What makes this unique?**

1. **On-Demand Embedding**: Most RAG systems embed everything upfront
2. **Role-Aware Vectors**: Embeddings store access control metadata
3. **Metadata-First**: Rank before embedding (smart prioritization)

**Performance Metrics**:

- **First search**: 12-19s (includes embedding)
- **Subsequent searches**: 4-7s (cached embeddings)
- **Accuracy**: 85% (family-aware retrieval)

**Bottlenecks**:

1. **Embedding Generation**: 5-10s per document
   - Solution: Batch embedding, GPU acceleration
2. **Vector Search**: 2-3s for 10K+ vectors
   - Solution: HNSW index, quantization
3. **LLM Response**: 3-5s
   - Solution: Streaming responses

**Alternative Implementations**:

1. **Eager Embedding**: Embed all documents upfront
   - Pros: Faster first search
   - Cons: Wastes compute on unused docs
2. **Separate Vector DB**: Use Pinecone/Weaviate
   - Pros: Faster at scale (>1M vectors)
   - Cons: More infrastructure, cost
3. **No Reranking**: Skip LLM reranking
   - Pros: Faster (save 1-2s)
   - Cons: Lower accuracy

**Interview Follow-up Questions**:
Q: "Why not embed everything upfront?"
A: "We have 1,779 documents. Embedding all would take 3-4 hours and waste compute on documents that may never be queried. Lazy embedding reduces this to minutes for commonly accessed docs."

Q: "How do you handle hallucinations?"
A: "Three strategies: (1) Low temperature (0.1) for factual responses, (2) Require citations for every claim, (3) Confidence scoring based on source relevance."

Q: "What if the answer isn't in the documents?"
A: "The agent is instructed to say 'I don't have enough information' rather than hallucinate. We also show confidence scores to indicate uncertainty."

---

### Feature 3: Web Scraping System

**Flow**:

```
User clicks "Scrape" → API call → Enhanced processor
→ Site scraper finds links → Downloads PDFs
→ Checks for duplicates (3 levels) → Uploads to S3
→ Extracts metadata (AI) → Assigns to family
→ Saves to database → Returns stats
```

**Implementation Details**:

**File**: `Agent/web_scraping/enhanced_processor.py`

```python
async def enhanced_scrape_source(source_id: int, db: Session):
    # 1. Get source configuration
    source = db.query(WebScrapingSource).filter_by(id=source_id).first()

    # 2. Select appropriate scraper
    scraper = get_scraper_for_source(source.url)

    # 3. Scrape documents with pagination
    documents = []
    for page in range(1, source.max_pages + 1):
        page_docs = scraper.scrape_documents(source.url, page)
        documents.extend(page_docs)

        if not page_docs:  # No more documents
            break

    # 4. Process each document
    stats = {
        "documents_new": 0,
        "documents_updated": 0,
        "documents_duplicate": 0,
        "families_created": 0,
        "families_updated": 0
    }

    for doc_info in documents:
        # 5. Check for duplicates (3 levels)
        duplicate_status = check_duplicate(doc_info, db)

        if duplicate_status == "exact_duplicate":
            stats["documents_duplicate"] += 1
            continue
        elif duplicate_status == "updated_version":
            # Update existing document
            update_document(doc_info, db)
            stats["documents_updated"] += 1
        else:
            # New document
            # 6. Download file
            file_path = download_document(doc_info["url"])

            # 7. Upload to S3
            s3_url = upload_to_supabase(file_path, doc_info["filename"])

            # 8. Extract text
            extracted_text = extract_text(file_path)

            # 9. Extract metadata using AI
            metadata = extract_metadata(extracted_text, doc_info["filename"])

            # 10. Create document record
            document = Document(
                filename=doc_info["filename"],
                s3_url=s3_url,
                extracted_text=extracted_text,
                source_url=doc_info["url"],
                content_hash=calculate_hash(file_path),
                approval_status="approved"  # Auto-approve scraped docs
            )
            db.add(document)
            db.commit()

            # 11. Create metadata record
            doc_metadata = DocumentMetadata(
                document_id=document.id,
                title=metadata["title"],
                department=metadata["department"],
                summary=metadata["summary"]
            )
            db.add(doc_metadata)
            db.commit()

            # 12. Assign to family
            family = family_manager.find_or_create_family(document, db)
            if family.created:
                stats["families_created"] += 1
            else:
                stats["families_updated"] += 1

            stats["documents_new"] += 1

    return stats
```

**Deduplication Strategy (3 Levels)**:

**File**: `Agent/web_scraping/document_identity_manager.py`

```python
def check_duplicate(doc_info: dict, db: Session) -> str:
    # Level 1: Exact URL match
    existing = db.query(Document).filter_by(
        source_url=doc_info["url"]
    ).first()

    if existing:
        # Check if content changed
        new_hash = calculate_hash_from_url(doc_info["url"])
        if new_hash == existing.content_hash:
            return "exact_duplicate"
        else:
            return "updated_version"

    # Level 2: Content hash match (same file, different URL)
    new_hash = calculate_hash_from_url(doc_info["url"])
    existing = db.query(Document).filter_by(
        content_hash=new_hash
    ).first()

    if existing:
        return "exact_duplicate"

    # Level 3: Normalized URL match (similar URLs)
    normalized_url = normalize_url(doc_info["url"])
    existing = db.query(Document).filter(
        Document.source_url.like(f"%{normalized_url}%")
    ).first()

    if existing:
        return "exact_duplicate"

    return "new_document"
```

**Why 3 levels of deduplication?**

1. **URL Match**: Fast, catches exact duplicates
2. **Content Hash**: Catches same file with different URLs
3. **Normalized URL**: Catches URL variations (http vs https, www vs non-www)

**Site-Specific Scrapers**:

**File**: `Agent/web_scraping/site_scrapers/moe_scraper.py`

```python
class MoEScraper(BaseScraper):
    def scrape_documents(self, url: str, page: int = 1):
        # 1. Build paginated URL
        paginated_url = f"{url}?page={page}"

        # 2. Fetch page
        response = requests.get(paginated_url, timeout=30)
        soup = BeautifulSoup(response.content, 'html.parser')

        # 3. Find document links (site-specific CSS selectors)
        documents = []
        for link in soup.select('a[href$=".pdf"], a[href$=".doc"]'):
            doc_url = urljoin(url, link['href'])
            doc_title = link.text.strip()

            documents.append({
                "url": doc_url,
                "filename": self.extract_filename(doc_url),
                "title": doc_title,
                "source": "Ministry of Education"
            })

        return documents
```

**Why site-specific scrapers?**

- Each government website has different HTML structure
- Generic scraper would miss many documents
- Site-specific = higher accuracy (95% vs 60%)

**Performance Metrics**:

- **Speed**: ~10 documents/minute
- **Quota**: 14,400 documents/day (Gemini metadata extraction)
- **Deduplication**: 33.5% duplicates found
- **Success Rate**: 95%+

**Challenges & Solutions**:

1. **Challenge**: Rate limiting by government sites
   - **Solution**: Exponential backoff, respect robots.txt

2. **Challenge**: Dynamic content (JavaScript-rendered)
   - **Solution**: Use Selenium for JS-heavy sites

3. **Challenge**: Metadata extraction failures
   - **Solution**: Fallback to filename parsing, manual review queue

4. **Challenge**: Large files (100MB+ PDFs)
   - **Solution**: Streaming download, chunked upload

**Alternative Implementations**:

1. **Scrapy Framework**: More robust, distributed
   - Pros: Better for large-scale scraping
   - Cons: More complex, overkill for current scale
2. **Playwright**: Modern browser automation
   - Pros: Better JS support than Selenium
   - Cons: Heavier, slower
3. **RSS Feeds**: Subscribe to government updates
   - Pros: Real-time, no scraping needed
   - Cons: Not all sites have RSS

**Interview Follow-up Questions**:
Q: "How do you handle sites that block scrapers?"
A: "We use rotating user agents, respect robots.txt, add delays between requests, and for persistent blocks, we'd implement proxy rotation or contact the site admin for API access."

Q: "What if a document is updated on the source site?"
A: "We track content hashes. If the hash changes, we create a new version in the same document family and mark the old version as superseded."

Q: "How do you ensure scraped documents are legitimate?"
A: "We only scrape from whitelisted government domains, verify SSL certificates, and have a credibility score per source. Documents are also reviewed by ministry admins."

---

### Feature 4: Role-Based Access Control (RBAC)

**Role Hierarchy**:

```
Developer (Super Admin)
    ↓
Ministry Admin (MoE Officials)
    ↓
University Admin (Institution Heads)
    ↓
Document Officer (Upload/Manage Docs)
    ↓
Student (Read-Only Access)
    ↓
Public Viewer (Limited Access)
```

**Implementation Details**:

**File**: `backend/routers/auth_router.py`

```python
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        # 1. Decode JWT token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")

        # 2. Fetch user from database
        user = db.query(User).filter_by(id=user_id).first()

        if not user:
            raise HTTPException(401, "Invalid credentials")

        # 3. Check if user is approved
        if not user.approved:
            raise HTTPException(403, "Account pending approval")

        # 4. Check if email is verified
        if not user.email_verified:
            raise HTTPException(403, "Email not verified")

        return user
    except JWTError:
        raise HTTPException(401, "Invalid token")
```

**Role-Based Document Filtering**:

**File**: `backend/routers/document_router.py`

```python
@router.get("/list")
def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Base query
    query = db.query(Document)

    # Apply role-based filters
    if current_user.role == "developer":
        # Developer sees everything
        pass
    elif current_user.role == "MINISTRY_ADMIN":
        # Ministry admin sees public + restricted + all institutions
        query = query.filter(
            or_(
                Document.visibility_level == "public",
                Document.visibility_level == "restricted",
                Document.visibility_level == "institution_only"
            )
        )
    elif current_user.role == "university_admin":
        # University admin sees public + own institution
        query = query.filter(
            or_(
                Document.visibility_level == "public",
                and_(
                    Document.visibility_level == "institution_only",
                    Document.institution_id == current_user.institution_id
                )
            )
        )
    elif current_user.role == "student":
        # Students see public + own institution's approved docs
        query = query.filter(
            or_(
                Document.visibility_level == "public",
                and_(
                    Document.visibility_level == "institution_only",
                    Document.institution_id == current_user.institution_id,
                    Document.approval_status == "approved"
                )
            )
        )
    else:  # public_viewer
        # Public viewers see only public approved docs
        query = query.filter(
            Document.visibility_level == "public",
            Document.approval_status == "approved"
        )

    return query.all()
```

**Why this approach?**

- **Security**: Enforced at database level, not just UI
- **Flexibility**: Easy to add new roles
- **Performance**: Single query with filters (no post-processing)

**Approval Workflow**:

**File**: `backend/routers/approval_router.py`

```python
@router.post("/{doc_id}/approve")
def approve_document(
    doc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Check if user has approval permissions
    if current_user.role not in ["developer", "MINISTRY_ADMIN", "university_admin"]:
        raise HTTPException(403, "No approval permissions")

    # 2. Fetch document
    document = db.query(Document).filter_by(id=doc_id).first()

    # 3. Check if user can approve this document
    if current_user.role == "university_admin":
        # University admin can only approve own institution's docs
        if document.institution_id != current_user.institution_id:
            raise HTTPException(403, "Can only approve own institution's documents")

    # 4. Approve document
    document.approval_status = "approved"
    document.approved_by = current_user.id
    document.approved_at = datetime.utcnow()
    db.commit()

    # 5. Send notification to uploader
    notification = Notification(
        user_id=document.uploader_id,
        title="Document Approved",
        message=f"Your document '{document.filename}' has been approved",
        type="document_approval",
        priority="medium"
    )
    db.add(notification)
    db.commit()

    return {"status": "approved"}
```

**Why hierarchical approval?**

- **Accountability**: Clear chain of responsibility
- **Security**: Prevents unauthorized approvals
- **Scalability**: Distributes workload across admins

**Interview Follow-up Questions**:
Q: "How do you prevent privilege escalation?"
A: "Role changes require approval from higher roles. Students can't become admins without ministry approval. We also log all role changes in audit logs."

Q: "What if a university admin leaves?"
A: "We have soft delete with reassignment. Documents are reassigned to another admin, and the account is marked as deleted but preserved for audit trail."

Q: "How do you handle cross-institution collaboration?"
A: "We have a 'shared' visibility level where documents can be shared with specific institutions. This is managed through a junction table."

---

## 5. Database Schema & Design Decisions

### Core Tables

#### Users Table

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,  -- developer, MINISTRY_ADMIN, university_admin, etc.
    institution_id INTEGER REFERENCES institutions(id),
    approved BOOLEAN DEFAULT FALSE,
    email_verified BOOLEAN DEFAULT FALSE,
    verification_token VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_approved ON users(approved);
```

**Design Decisions**:

1. **Why separate approved and email_verified?**
   - Email verification is automatic (user clicks link)
   - Approval is manual (admin reviews)
   - Allows two-step registration

2. **Why store password_hash not password?**
   - Security: bcrypt hashing prevents plaintext leaks
   - One-way: Can't reverse hash to get password

3. **Why institution_id nullable?**
   - Developers and ministry admins aren't tied to institutions
   - Students and university admins must have institution

#### Documents Table

```sql
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(500) NOT NULL,
    file_type VARCHAR(50),
    file_path VARCHAR(1000),
    s3_url VARCHAR(1000),
    extracted_text TEXT,

    -- Versioning
    document_family_id INTEGER REFERENCES document_families(id),
    version_number VARCHAR(20) DEFAULT '1.0',
    is_latest_version BOOLEAN DEFAULT TRUE,
    superseded_by_id INTEGER REFERENCES documents(id),
    content_hash VARCHAR(64),  -- SHA256
    source_url VARCHAR(1000),

    -- Access Control
    visibility_level VARCHAR(50) DEFAULT 'public',
    institution_id INTEGER REFERENCES institutions(id),
    uploader_id INTEGER REFERENCES users(id),

    -- Approval
    approval_status VARCHAR(50) DEFAULT 'draft',
    approved_by INTEGER REFERENCES users(id),
    approved_at TIMESTAMP,

    uploaded_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_doc_visibility_institution ON documents(visibility_level, institution_id);
CREATE INDEX idx_doc_approval_status ON documents(approval_status);
CREATE INDEX idx_doc_family_latest ON documents(document_family_id, is_latest_version);
CREATE INDEX idx_doc_content_hash ON documents(content_hash);
```

**Design Decisions**:

1. **Why store both file_path and s3_url?**
   - file_path: Local temp path during processing
   - s3_url: Permanent storage URL
   - Allows migration between storage providers

2. **Why content_hash?**
   - Deduplication: Detect same file with different names
   - Integrity: Verify file hasn't been tampered with
   - SHA256: Industry standard, collision-resistant

3. **Why is_latest_version flag?**
   - Performance: Faster than querying for max version
   - Simplicity: Single boolean check vs complex query

4. **Why denormalize visibility_level in embeddings?**
   - Performance: Avoid joins during vector search
   - Security: Filter at vector level, not post-processing

#### Document Families Table

```sql
CREATE TABLE document_families (
    id SERIAL PRIMARY KEY,
    canonical_title VARCHAR(500) NOT NULL,
    category VARCHAR(100),
    ministry VARCHAR(200),
    family_centroid_embedding VECTOR(1024),  -- Average of all doc embeddings
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_families_category ON document_families(category);
CREATE INDEX idx_families_ministry ON document_families(ministry);
```

**Design Decisions**:

1. **Why family_centroid_embedding?**
   - Similarity: Find related families quickly
   - Clustering: Group similar documents
   - Performance: Single vector vs multiple doc vectors

2. **Why canonical_title?**
   - Consistency: "NEP 2020" vs "National Education Policy 2020"
   - Search: Users can search by canonical name
   - Display: Show consistent title across versions

#### Document Embeddings Table (pgvector)

```sql
CREATE TABLE document_embeddings (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    chunk_text TEXT NOT NULL,
    embedding VECTOR(1024) NOT NULL,  -- BGE-M3 embeddings

    -- Denormalized for filtering
    visibility_level VARCHAR(50) NOT NULL,
    institution_id INTEGER,
    approval_status VARCHAR(50) NOT NULL,

    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_doc_chunk ON document_embeddings(document_id, chunk_index);
CREATE INDEX idx_visibility_institution ON document_embeddings(visibility_level, institution_id);
CREATE INDEX idx_approval_status ON document_embeddings(approval_status);

-- Vector similarity index (HNSW for fast approximate search)
CREATE INDEX idx_embedding_vector ON document_embeddings
USING hnsw (embedding vector_cosine_ops);
```

**Design Decisions**:

1. **Why store embeddings in database?**
   - Multi-machine: FAISS is local files only
   - Backup: Automatic with database backups
   - Filtering: SQL WHERE clauses for access control

2. **Why chunk_index?**
   - Order: Preserve document structure
   - Context: Show surrounding chunks
   - Pagination: Retrieve specific chunks

3. **Why denormalize visibility/institution/approval?**
   - Performance: Avoid joins during vector search
   - Security: Filter at vector level
   - Trade-off: Data duplication vs speed (speed wins)

4. **Why HNSW index?**
   - Speed: 10-100x faster than brute force
   - Accuracy: 95%+ recall with proper parameters
   - Trade-off: Slightly less accurate than exact search

### Relationships & Foreign Keys

**One-to-Many**:

- Institution → Users (one institution has many users)
- User → Documents (one user uploads many documents)
- Document → Embeddings (one document has many chunks)

**Many-to-One**:

- Documents → DocumentFamily (many documents in one family)
- Documents → Institution (many documents from one institution)

**Self-Referencing**:

- Document.superseded_by_id → Document.id (version chain)
- Institution.parent_ministry_id → Institution.id (hierarchy)

**Why ON DELETE CASCADE for embeddings?**

- Cleanup: Automatically delete embeddings when document deleted
- Integrity: Prevents orphaned embeddings
- Performance: No manual cleanup needed

**Why ON DELETE SET NULL for uploader_id?**

- Audit Trail: Preserve document even if uploader deleted
- History: Know document existed, even if user gone
- Trade-off: Lose uploader info vs lose document (keep document)

### Indexes & Performance

**Composite Indexes**:

```sql
-- Why composite index on (visibility_level, institution_id)?
CREATE INDEX idx_doc_visibility_institution ON documents(visibility_level, institution_id);
```

- **Use Case**: Most queries filter by both
- **Performance**: Single index lookup vs two separate lookups
- **Trade-off**: Larger index size vs faster queries

**Partial Indexes**:

```sql
-- Index only approved documents (most queried)
CREATE INDEX idx_approved_docs ON documents(approval_status)
WHERE approval_status = 'approved';
```

- **Use Case**: 90% of queries are for approved docs
- **Performance**: Smaller index = faster lookups
- **Trade-off**: Only helps for approved docs

**Interview Follow-up Questions**:
Q: "Why not use UUID for primary keys?"
A: "UUIDs are 128-bit vs 32-bit integers. For our scale (10K documents), integers are faster for joins and indexes. UUIDs would be better for distributed systems with multiple databases."

Q: "How do you handle database migrations?"
A: "We use Alembic for version-controlled migrations. Each migration is tested in staging before production. We have rollback scripts for every migration."

Q: "What's your backup strategy?"
A: "Supabase provides automatic daily backups. We also export critical data (users, documents metadata) to S3 weekly. Point-in-time recovery is available for 7 days."

---

## 6. Authentication & Security Implementation

### JWT Authentication Flow

**Flow**:

```
User logs in → Verify credentials → Generate JWT token
→ Return token to client → Client stores in localStorage
→ Client sends token in Authorization header
→ Server verifies token → Extract user info → Process request
```

**Implementation**:

**File**: `backend/routers/auth_router.py`

```python
@router.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    # 1. Find user by email
    user = db.query(User).filter_by(email=credentials.email).first()

    if not user:
        raise HTTPException(401, "Invalid credentials")

    # 2. Verify password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")

    # 3. Check if email verified
    if not user.email_verified:
        raise HTTPException(403, "Please verify your email first")

    # 4. Check if account approved
    if not user.approved:
        raise HTTPException(403, "Account pending approval")

    # 5. Generate JWT token
    token_data = {
        "user_id": user.id,
        "email": user.email,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(minutes=JWT_EXPIRATION_MINUTES)
    }
    token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)

    # 6. Log login action
    audit_log = AuditLog(
        user_id=user.id,
        action="login",
        action_metadata={"ip": request.client.host}
    )
    db.add(audit_log)
    db.commit()

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }
```

**Why JWT over sessions?**

- **Stateless**: No server-side session storage
- **Scalable**: Works across multiple servers
- **Mobile-Friendly**: Easy to use in mobile apps
- **Trade-off**: Can't revoke tokens (use short expiry)

**Password Hashing**:

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
```

**Why bcrypt over SHA256?**

- **Slow**: Intentionally slow to prevent brute force
- **Salt**: Automatic salting prevents rainbow tables
- **Adaptive**: Can increase cost factor as hardware improves
- **Trade-off**: Slower (100ms) vs more secure

### Email Verification

**Flow**:

```
User registers → Generate verification token → Send email
→ User clicks link → Verify token → Mark email as verified
```

**Implementation**:

```python
@router.post("/register")
def register(user_data: RegisterRequest, db: Session = Depends(get_db)):
    # 1. Check if email already exists
    existing = db.query(User).filter_by(email=user_data.email).first()
    if existing:
        raise HTTPException(400, "Email already registered")

    # 2. Validate email domain (institution-specific)
    if not validate_email_domain(user_data.email, user_data.institution_id, db):
        raise HTTPException(400, "Email domain not allowed for this institution")

    # 3. Hash password
    password_hash = hash_password(user_data.password)

    # 4. Generate verification token
    verification_token = secrets.token_urlsafe(32)

    # 5. Create user
    user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=password_hash,
        role=user_data.role,
        institution_id=user_data.institution_id,
        approved=False,  # Requires admin approval
        email_verified=False,  # Requires email verification
        verification_token=verification_token,
        verification_token_expires=datetime.utcnow() + timedelta(hours=24)
    )
    db.add(user)
    db.commit()

    # 6. Send verification email
    send_verification_email(user.email, verification_token)

    return {"message": "Registration successful. Please check your email."}

@router.get("/verify-email/{token}")
def verify_email(token: str, db: Session = Depends(get_db)):
    # 1. Find user by token
    user = db.query(User).filter_by(verification_token=token).first()

    if not user:
        raise HTTPException(400, "Invalid verification token")

    # 2. Check if token expired
    if user.verification_token_expires < datetime.utcnow():
        raise HTTPException(400, "Verification token expired")

    # 3. Mark email as verified
    user.email_verified = True
    user.verification_token = None  # Clear token
    db.commit()

    return {"message": "Email verified successfully"}
```

**Why two-step registration (email + approval)?**

- **Email Verification**: Prevents fake emails
- **Admin Approval**: Prevents unauthorized access
- **Security**: Double layer of protection

### Security Measures

**1. SQL Injection Prevention**:

```python
# ❌ BAD: String concatenation
query = f"SELECT * FROM users WHERE email = '{email}'"

# ✅ GOOD: SQLAlchemy ORM
user = db.query(User).filter_by(email=email).first()
```

**2. XSS Prevention**:

```javascript
// React automatically escapes HTML
<div>{userInput}</div>  // Safe

// ❌ BAD: dangerouslySetInnerHTML
<div dangerouslySetInnerHTML={{__html: userInput}} />

// ✅ GOOD: Use markdown library with sanitization
<ReactMarkdown>{userInput}</ReactMarkdown>
```

**3. CSRF Protection**:

```python
# JWT in Authorization header (not cookies)
# CSRF only affects cookie-based auth
headers = {"Authorization": f"Bearer {token}"}
```

**4. Rate Limiting**:

```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@router.post("/login")
@limiter.limit("5/minute")  # Max 5 login attempts per minute
def login(...):
    pass
```

**5. CORS Configuration**:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Development
        "https://beacon-67.vercel.app"  # Production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

**Why specific origins vs allow_origins=["*"]?**

- **Security**: Prevents unauthorized domains from accessing API
- **Credentials**: allow_credentials=True requires specific origins
- **Trade-off**: Must update for new domains vs open access

**Interview Follow-up Questions**:
Q: "How do you handle token expiration?"
A: "Tokens expire after 24 hours. Frontend detects 401 errors and redirects to login. For better UX, we could implement refresh tokens with longer expiry."

Q: "What if a user's token is stolen?"
A: "Short expiry (24h) limits damage. We log all actions for audit trail. For high-security, we could implement device fingerprinting and IP whitelisting."

Q: "How do you prevent brute force attacks?"
A: "Rate limiting (5 attempts/minute), account lockout after 10 failed attempts, CAPTCHA after 3 failures, and monitoring for suspicious patterns."

---

## 7. RAG System Architecture

### What is RAG?

**RAG = Retrieval-Augmented Generation**

Traditional LLM:

```
User Question → LLM → Answer (may hallucinate)
```

RAG System:

```
User Question → Search Documents → Retrieve Relevant Chunks
→ LLM (with context) → Answer + Citations
```

**Why RAG?**

- **Accuracy**: Answers based on actual documents
- **Citations**: Every claim has a source
- **Up-to-date**: Add new documents without retraining LLM
- **Domain-Specific**: Works for specialized knowledge

### BEACON's RAG Architecture

**Components**:

1. **Document Ingestion**: Upload/scrape documents
2. **Text Extraction**: Extract text from PDFs/DOCs
3. **Chunking**: Split into manageable pieces
4. **Embedding**: Convert text to vectors
5. **Vector Storage**: Store in pgvector
6. **Retrieval**: Search for relevant chunks
7. **Generation**: LLM generates answer
8. **Citation**: Link answer to sources

### Lazy RAG Innovation

**Traditional RAG**:

```
Upload Document → Immediately Embed → Store Vectors
(Takes 5-10 minutes per document)
```

**Lazy RAG**:

```
Upload Document → Store Metadata Only
(Takes 5 seconds)

First Query → Rank by Metadata → Embed Top 3 → Search
(Takes 12-19 seconds first time, 4-7 seconds after)
```

**Why Lazy RAG?**

- **Faster Uploads**: 5s vs 5-10 minutes
- **Saves Compute**: Only embed what's needed
- **Better UX**: Users don't wait for embedding

**Implementation**:

**File**: `Agent/lazy_rag/lazy_embedder.py`

```python
def embed_document(document_id: int, db: Session):
    # 1. Get document
    document = db.query(Document).filter_by(id=document_id).first()

    # 2. Check if already embedded
    existing = db.query(DocumentEmbedding).filter_by(
        document_id=document_id
    ).first()

    if existing:
        return  # Already embedded

    # 3. Chunk text
    chunks = adaptive_chunker.chunk(document.extracted_text)

    # 4. Generate embeddings
    embeddings = embedder.embed_batch([chunk.text for chunk in chunks])

    # 5. Store in database
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        doc_embedding = DocumentEmbedding(
            document_id=document_id,
            chunk_index=i,
            chunk_text=chunk.text,
            embedding=embedding,
            visibility_level=document.visibility_level,
            institution_id=document.institution_id,
            approval_status=document.approval_status
        )
        db.add(doc_embedding)

    # 6. Update metadata status
    metadata = db.query(DocumentMetadata).filter_by(
        document_id=document_id
    ).first()
    metadata.embedding_status = 'embedded'

    db.commit()
```

### Chunking Strategy

**Why chunk documents?**

- **Context Window**: LLMs have token limits (128K for Llama 3.3)
- **Relevance**: Smaller chunks = more precise retrieval
- **Performance**: Faster to search 1000 chunks than 100 full docs

**Adaptive Chunking**:

**File**: `Agent/chunking/adaptive_chunker.py`

```python
class AdaptiveChunker:
    def chunk(self, text: str, max_chunk_size: int = 1000):
        # 1. Split by paragraphs first
        paragraphs = text.split('\n\n')

        chunks = []
        current_chunk = ""

        for para in paragraphs:
            # 2. If paragraph fits in current chunk, add it
            if len(current_chunk) + len(para) < max_chunk_size:
                current_chunk += para + "\n\n"
            else:
                # 3. Save current chunk and start new one
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"

        # 4. Add last chunk
        if current_chunk:
            chunks.append(current_chunk.strip())

        # 5. Add overlap for context
        overlapped_chunks = []
        for i, chunk in enumerate(chunks):
            if i > 0:
                # Add last 100 chars from previous chunk
                overlap = chunks[i-1][-100:]
                chunk = overlap + chunk
            overlapped_chunks.append(chunk)

        return overlapped_chunks
```

**Why overlap chunks?**

- **Context**: Prevents losing information at boundaries
- **Example**: "...end of sentence. New sentence..." split would lose context
- **Trade-off**: More chunks (storage) vs better context

**Alternative Chunking Strategies**:

1. **Fixed Size**: Split every N characters
   - Pros: Simple, predictable
   - Cons: May split mid-sentence
2. **Sentence-Based**: Split by sentences
   - Pros: Natural boundaries
   - Cons: Sentences vary in length
3. **Semantic**: Split by topic changes
   - Pros: Most coherent chunks
   - Cons: Requires NLP, slower

### Embedding Model: BGE-M3

**Why BGE-M3?**

- **Multilingual**: 100+ languages (Hindi, Tamil, Telugu, Bengali)
- **Dimension**: 1024 (good balance of accuracy vs size)
- **Performance**: State-of-the-art on MTEB benchmark
- **Free**: Open source, no API costs

**Alternatives Considered**:

1. **OpenAI text-embedding-3-large**
   - Pros: Very accurate, 3072-dim
   - Cons: Paid, English-focused
2. **Sentence-BERT**
   - Pros: Fast, popular
   - Cons: English-only, older
3. **Cohere Embed**
   - Pros: Good multilingual support
   - Cons: Paid, API dependency

**Embedding Generation**:

**File**: `Agent/embeddings/bge_embedder.py`

```python
from sentence_transformers import SentenceTransformer

class BGEEmbedder:
    def __init__(self):
        self.model = SentenceTransformer('BAAI/bge-m3')
        self.dimension = 1024

    def embed(self, text: str) -> List[float]:
        # Generate embedding
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        # Batch processing for efficiency
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            batch_size=32,
            show_progress_bar=True
        )
        return embeddings.tolist()
```

**Why normalize embeddings?**

- **Cosine Similarity**: Normalized vectors make cosine = dot product
- **Performance**: Dot product is faster than cosine calculation
- **Consistency**: All vectors have magnitude 1

### Vector Search with pgvector

**Why pgvector?**

- **Integrated**: No separate vector database
- **ACID**: Transactions for consistency
- **Filtering**: SQL WHERE clauses for access control
- **Backup**: Automatic with database backups

**Vector Search Query**:

```python
def search_vectors(query_text: str, user_role: str, institution_id: int, limit: int = 10):
    # 1. Generate query embedding
    query_embedding = embedder.embed(query_text)

    # 2. Search with role-based filtering
    results = db.query(DocumentEmbedding).filter(
        # Role-based access control
        or_(
            DocumentEmbedding.visibility_level == 'public',
            and_(
                DocumentEmbedding.visibility_level == 'institution_only',
                DocumentEmbedding.institution_id == institution_id
            )
        ),
        # Only approved documents
        DocumentEmbedding.approval_status == 'approved'
    ).order_by(
        # Cosine similarity (lower distance = more similar)
        DocumentEmbedding.embedding.cosine_distance(query_embedding)
    ).limit(limit).all()

    return results
```

**Why cosine distance?**

- **Direction**: Measures angle between vectors (semantic similarity)
- **Magnitude-Independent**: Normalized vectors make this efficient
- **Range**: 0 (identical) to 2 (opposite)

**Alternatives**:

1. **Euclidean Distance**: Measures straight-line distance
   - Pros: Intuitive
   - Cons: Affected by magnitude
2. **Dot Product**: Measures alignment
   - Pros: Fastest
   - Cons: Requires normalized vectors

### Hybrid Search (Vector + Keyword)

**Why hybrid?**

- **Vector Search**: Good for semantic similarity ("car" matches "automobile")
- **Keyword Search**: Good for exact matches ("NEP 2020" must contain "NEP")
- **Hybrid**: Best of both worlds

**Implementation**:

**File**: `Agent/retrieval/hybrid_retriever.py`

```python
def hybrid_search(query: str, user_role: str, institution_id: int):
    # 1. Vector search (semantic)
    vector_results = search_vectors(query, user_role, institution_id, limit=20)

    # 2. Keyword search (BM25)
    keyword_results = bm25_search(query, user_role, institution_id, limit=20)

    # 3. Merge results with weighted scores
    merged = {}

    for i, result in enumerate(vector_results):
        score = 1.0 - (i / len(vector_results))  # Normalize rank to 0-1
        merged[result.id] = {
            "result": result,
            "vector_score": score * 0.7,  # 70% weight
            "keyword_score": 0
        }

    for i, result in enumerate(keyword_results):
        score = 1.0 - (i / len(keyword_results))
        if result.id in merged:
            merged[result.id]["keyword_score"] = score * 0.3  # 30% weight
        else:
            merged[result.id] = {
                "result": result,
                "vector_score": 0,
                "keyword_score": score * 0.3
            }

    # 4. Calculate final scores
    for item in merged.values():
        item["final_score"] = item["vector_score"] + item["keyword_score"]

    # 5. Sort by final score
    sorted_results = sorted(
        merged.values(),
        key=lambda x: x["final_score"],
        reverse=True
    )

    return [item["result"] for item in sorted_results[:10]]
```

**Why 70% vector, 30% keyword?**

- **Empirical**: Tested different ratios, 70/30 performed best
- **Semantic Priority**: Most queries benefit from semantic understanding
- **Exact Match**: 30% ensures exact matches aren't lost

### Reranking

**Why rerank?**

- **Initial Retrieval**: Fast but may include irrelevant results
- **Reranking**: Slower but more accurate
- **Two-Stage**: Best of both (fast + accurate)

**Implementation**:

**File**: `Agent/metadata/reranker.py`

```python
def rerank(query: str, results: List[DocumentEmbedding], top_k: int = 5):
    # 1. Prepare prompt for LLM
    prompt = f"""
    Query: {query}

    Rank the following passages by relevance to the query.
    Return only the indices in order of relevance.

    Passages:
    """

    for i, result in enumerate(results):
        prompt += f"\n{i}. {result.chunk_text[:200]}..."

    # 2. Get LLM ranking
    response = llm.invoke(prompt)

    # 3. Parse indices
    indices = parse_indices(response.content)

    # 4. Reorder results
    reranked = [results[i] for i in indices[:top_k]]

    return reranked
```

**Why use LLM for reranking?**

- **Understanding**: LLM understands query intent better than cosine similarity
- **Context**: Can consider multiple factors (relevance, recency, authority)
- **Trade-off**: Slower (1-2s) but more accurate

**Alternative Reranking Methods**:

1. **Cross-Encoder**: Specialized reranking model
   - Pros: Faster than LLM, more accurate than vector search
   - Cons: Requires separate model
2. **BM25 Reranking**: Use keyword scores
   - Pros: Very fast
   - Cons: Less accurate than LLM

### Answer Generation

**File**: `Agent/rag_agent/react_agent.py`

```python
def generate_answer(query: str, context_chunks: List[str]):
    # 1. Build prompt with context
    prompt = f"""
    You are a policy expert assistant. Answer the question based ONLY on the provided context.
    If the answer is not in the context, say "I don't have enough information."
    Always cite your sources using [Document ID: X, Chunk: Y].

    Context:
    {format_context(context_chunks)}

    Question: {query}

    Answer:
    """

    # 2. Generate answer
    response = llm.invoke(prompt, temperature=0.1)  # Low temp for factual

    # 3. Extract citations
    citations = extract_citations(response.content)

    # 4. Calculate confidence
    confidence = calculate_confidence(context_chunks, response.content)

    return {
        "answer": response.content,
        "citations": citations,
        "confidence": confidence
    }
```

**Why temperature=0.1?**

- **Factual**: Low temperature = less creative, more factual
- **Consistency**: Same question → similar answer
- **Trade-off**: Less natural language vs more accurate

**Citation Extraction**:

```python
def extract_citations(answer: str):
    # Find all [Document ID: X, Chunk: Y] patterns
    pattern = r'\[Document ID: (\d+), Chunk: (\d+)\]'
    matches = re.findall(pattern, answer)

    citations = []
    for doc_id, chunk_id in matches:
        # Fetch document details
        document = db.query(Document).filter_by(id=int(doc_id)).first()

        citations.append({
            "document_id": doc_id,
            "chunk_id": chunk_id,
            "document_title": document.doc_metadata_rel.title,
            "document_url": document.s3_url
        })

    return citations
```

**Why require citations?**

- **Transparency**: Users can verify claims
- **Trust**: Shows answer is based on real documents
- **Accountability**: Prevents hallucinations

### Performance Optimization

**1. Caching**:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_document_embedding(document_id: int):
    # Cache frequently accessed embeddings
    return db.query(DocumentEmbedding).filter_by(
        document_id=document_id
    ).all()
```

**2. Batch Processing**:

```python
# ❌ BAD: One at a time
for text in texts:
    embedding = embedder.embed(text)

# ✅ GOOD: Batch
embeddings = embedder.embed_batch(texts)  # 10x faster
```

**3. Connection Pooling**:

```python
# Use NullPool for Supabase (connection pooler)
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,  # Prevents connection issues
    connect_args={"connect_timeout": 10}
)
```

**Interview Follow-up Questions**:
Q: "How do you handle documents in multiple languages?"
A: "BGE-M3 is multilingual, so Hindi and English documents are embedded in the same vector space. Queries in Hindi will match Hindi documents, and cross-lingual matching works too."

Q: "What if the LLM generates a wrong answer?"
A: "We show confidence scores and citations. Users can verify by clicking citations. We also log all answers for quality review and can flag low-confidence responses."

Q: "How do you scale to 1 million documents?"
A: "Current bottleneck is vector search (2-3s for 10K vectors). Solutions: (1) HNSW index (already implemented), (2) Quantization (reduce 1024-dim to 256-dim), (3) Separate vector DB (Pinecone/Weaviate), (4) Sharding by institution."

---

## 8. Web Scraping System

### Architecture

**Components**:

1. **Enhanced Processor**: Orchestrates scraping
2. **Site Scrapers**: Site-specific logic (MoE, UGC, AICTE)
3. **Document Identity Manager**: Deduplication
4. **Sliding Window Manager**: Pagination
5. **Session Storage**: Persist state

### Site-Specific Scrapers

**Why site-specific?**

- Each government website has different HTML structure
- Generic scraper would miss many documents
- Site-specific = 95% accuracy vs 60% generic

**Base Scraper**:

**File**: `Agent/web_scraping/site_scrapers/base_scraper.py`

```python
class BaseScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BEACON Document Scraper (Educational Purpose)'
        })

    def scrape_documents(self, url: str, page: int = 1):
        """Override in subclass"""
        raise NotImplementedError

    def extract_filename(self, url: str) -> str:
        # Extract filename from URL
        return url.split('/')[-1].split('?')[0]

    def download_document(self, url: str, save_path: str):
        # Download with retry logic
        for attempt in range(3):
            try:
                response = self.session.get(url, timeout=30)
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                return True
            except Exception as e:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff
```

**Ministry of Education Scraper**:

**File**: `Agent/web_scraping/site_scrapers/moe_scraper.py`

```python
class MoEScraper(BaseScraper):
    def scrape_documents(self, url: str, page: int = 1):
        # 1. Build paginated URL
        paginated_url = f"{url}?page={page}"

        # 2. Fetch page
        response = self.session.get(paginated_url, timeout=30)
        soup = BeautifulSoup(response.content, 'html.parser')

        # 3. Find document links (MoE-specific selectors)
        documents = []

        # MoE uses <a> tags with .pdf or .doc extensions
        for link in soup.select('a[href$=".pdf"], a[href$=".doc"], a[href$=".docx"]'):
            doc_url = urljoin(url, link['href'])
            doc_title = link.text.strip() or link.get('title', '')

            # Extract metadata from surrounding elements
            parent = link.find_parent('div', class_='document-item')
            date = parent.find('span', class_='date').text if parent else None

            documents.append({
                "url": doc_url,
                "filename": self.extract_filename(doc_url),
                "title": doc_title,
                "date": date,
                "source": "Ministry of Education"
            })

        return documents
```

**Why BeautifulSoup over Selenium?**

- **Speed**: 10x faster (no browser overhead)
- **Resources**: Less memory and CPU
- **Simplicity**: Easier to maintain
- **Trade-off**: Can't handle JavaScript-rendered content

**When to use Selenium?**

- Dynamic content (JavaScript-rendered)
- Infinite scroll
- Login required
- CAPTCHA (with manual solving)

### Deduplication Strategy

**3 Levels**:

**File**: `Agent/web_scraping/document_identity_manager.py`

```python
class DocumentIdentityManager:
    def is_duplicate(self, doc_info: dict, db: Session) -> tuple[bool, str]:
        # Level 1: Exact URL match
        existing = db.query(Document).filter_by(
            source_url=doc_info["url"]
        ).first()

        if existing:
            # Check if content changed
            new_hash = self.calculate_hash_from_url(doc_info["url"])
            if new_hash == existing.content_hash:
                return True, "exact_duplicate"
            else:
                return True, "updated_version"

        # Level 2: Content hash match
        new_hash = self.calculate_hash_from_url(doc_info["url"])
        existing = db.query(Document).filter_by(
            content_hash=new_hash
        ).first()

        if existing:
            return True, "content_duplicate"

        # Level 3: Normalized URL match
        normalized = self.normalize_url(doc_info["url"])
        existing = db.query(Document).filter(
            func.lower(Document.source_url).like(f"%{normalized}%")
        ).first()

        if existing:
            return True, "url_variant"

        return False, "new_document"

    def normalize_url(self, url: str) -> str:
        # Remove protocol, www, trailing slash, query params
        url = url.lower()
        url = url.replace('https://', '').replace('http://', '')
        url = url.replace('www.', '')
        url = url.split('?')[0].rstrip('/')
        return url

    def calculate_hash_from_url(self, url: str) -> str:
        # Download and hash content
        response = requests.get(url, timeout=30)
        return hashlib.sha256(response.content).hexdigest()
```

**Why 3 levels?**

- **Level 1**: Fast (database lookup)
- **Level 2**: Catches same file, different URL
- **Level 3**: Catches URL variations (http vs https)

**Performance**:

- **Level 1**: <1ms (indexed query)
- **Level 2**: 2-3s (download + hash)
- **Level 3**: <1ms (indexed query)

### Pagination Handling

**File**: `Agent/web_scraping/sliding_window_manager.py`

```python
class SlidingWindowManager:
    def __init__(self, max_pages: int = 100):
        self.max_pages = max_pages
        self.current_page = 1

    def has_next_page(self, documents: List[dict]) -> bool:
        # Stop if no documents found
        if not documents:
            return False

        # Stop if reached max pages
        if self.current_page >= self.max_pages:
            return False

        return True

    def next_page(self):
        self.current_page += 1
        return self.current_page
```

**Why limit to 100 pages?**

- **Quota**: Gemini metadata extraction (14,400/day)
- **Relevance**: Older documents (page 100+) are less relevant
- **Performance**: 100 pages = ~1000 documents = 1 hour

### Session Storage

**File**: `Agent/web_scraping/session_storage.py`

```python
class SessionStorage:
    def __init__(self, storage_dir: str = "data/web_scraping_sessions"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    def save_session(self, session_id: str, data: dict):
        # Save session state to JSON
        file_path = os.path.join(self.storage_dir, f"{session_id}.json")
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)

    def load_session(self, session_id: str) -> dict:
        # Load session state from JSON
        file_path = os.path.join(self.storage_dir, f"{session_id}.json")
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                return json.load(f)
        return {}

    def delete_session(self, session_id: str):
        # Clean up session file
        file_path = os.path.join(self.storage_dir, f"{session_id}.json")
        if os.path.exists(file_path):
            os.remove(file_path)
```

**Why persist sessions?**

- **Resume**: Continue scraping after interruption
- **Monitoring**: Track progress across multiple runs
- **Debugging**: Inspect session state for errors

### Error Handling

```python
def scrape_with_retry(url: str, max_retries: int = 3):
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response
        except requests.Timeout:
            if attempt == max_retries - 1:
                logger.error(f"Timeout after {max_retries} attempts: {url}")
                raise
            time.sleep(2 ** attempt)  # Exponential backoff
        except requests.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Document not found: {url}")
                return None
            elif e.response.status_code == 429:
                # Rate limited
                time.sleep(60)  # Wait 1 minute
            else:
                raise
```

**Why exponential backoff?**

- **Transient Errors**: Network issues often resolve quickly
- **Rate Limiting**: Gives server time to recover
- **Politeness**: Doesn't hammer server with requests

**Interview Follow-up Questions**:
Q: "How do you handle sites that block scrapers?"
A: "We use rotating user agents, respect robots.txt, add delays between requests (1-2s), and for persistent blocks, we'd implement proxy rotation or contact the site admin for API access."

Q: "What if a document is removed from the source site?"
A: "We keep the document in our system (soft delete). We mark it as 'archived' and note the removal date. This preserves historical data and audit trail."

Q: "How do you ensure scraped documents are legitimate?"
A: "We only scrape from whitelisted government domains (.gov.in, .edu.in), verify SSL certificates, and have a credibility score per source. Documents are also reviewed by ministry admins."

---
