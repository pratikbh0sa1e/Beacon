# 🎯 BEACON Platform - Interview Questions & Model Answers

## Table of Contents

1. [Project Overview Questions](#project-overview-questions)
2. [Architecture & Design Questions](#architecture--design-questions)
3. [Technology Stack Questions](#technology-stack-questions)
4. [Implementation Details Questions](#implementation-details-questions)
5. [Performance & Scalability Questions](#performance--scalability-questions)
6. [Security Questions](#security-questions)
7. [Advanced/Tricky Questions](#advancedtricky-questions)
8. [Behavioral Questions](#behavioral-questions)

---

## Project Overview Questions

### Q1: "Tell me about your project in 2 minutes."

**Model Answer**:
"BEACON is an AI-powered document management and policy intelligence platform I built for India's Ministry of Education. The core problem it solves is that government education policies are scattered across multiple websites with no centralized search or comparison tool.

The system has three main components:

1. **Automated Web Scraping**: Collects documents from government websites using site-specific scrapers with 3-level deduplication
2. **Intelligent RAG System**: Uses a lazy embedding strategy where documents are embedded on-demand rather than upfront, saving 80% compute time
3. **Role-Based Access Control**: Implements hierarchical permissions for 6 user types from students to ministry officials

Key innovations include:

- **Lazy RAG**: Rank by metadata first, embed only top matches (12-19s first search, 4-7s after)
- **Document Families**: Automatic version tracking and deduplication
- **Multilingual Support**: 100+ languages using BGE-M3 embeddings
- **Role-Aware Vectors**: Embeddings store access control metadata for security

The tech stack is FastAPI backend, React frontend, PostgreSQL with pgvector for vector search, and Google Gemini/Llama 3.3 for AI. Currently managing 1,779+ documents with 95%+ scraping accuracy."

**Follow-up Q**: "What was the biggest technical challenge?"
**Answer**: "The biggest challenge was implementing role-based access control in the RAG system. Traditional RAG systems don't filter by user permissions at the vector level. I solved this by denormalizing visibility metadata into the embeddings table, allowing SQL WHERE clauses during vector search. This ensures users only see documents they're authorized to access, without post-processing overhead."

---

### Q2: "Why did you build this project?"

**Model Answer**:
"This was built for Smart India Hackathon 2025, a national competition where we were given a problem statement by the Ministry of Education. The problem was that education policies are scattered across multiple government websites, making it difficult for administrators and students to find relevant information.

I chose this project because it combines three areas I'm passionate about:

1. **AI/ML**: Implementing RAG, embeddings, and LLMs
2. **System Design**: Building scalable architecture with proper access control
3. **Real-World Impact**: Solving an actual government problem

The project demonstrates full-stack capabilities - from web scraping and AI to database design and frontend development. It's production-ready and could genuinely help thousands of users in the education sector."

---

### Q3: "What makes your project unique compared to existing solutions?"

**Model Answer**:
"Three key innovations:

1. **Lazy RAG System**: Most RAG systems embed all documents upfront (5-10 minutes per document). My system embeds on-demand:
   - Upload: 5 seconds (metadata only)
   - First search: 12-19 seconds (embed top 3 matches)
   - Subsequent: 4-7 seconds (cached)
   - This saves 80% compute and provides instant uploads

2. **Document Families**: Automatic version tracking and deduplication:
   - Groups related documents (NEP 2020 v1, v2, v3)
   - Tracks superseded versions
   - Prevents duplicate search results
   - 33.5% of scraped documents are duplicates caught by this system

3. **Role-Based RAG**: Security built into vector search:
   - Embeddings store visibility metadata
   - SQL filters during vector search (not post-processing)
   - Ensures users only see authorized documents
   - No performance penalty for security

Existing solutions like ChatPDF or Perplexity don't have:

- Automated document ingestion (web scraping)
- Role-based access control
- Version tracking
- Multilingual support for Indian languages"

---

## Architecture & Design Questions

### Q4: "Walk me through the complete data flow when a user asks a question."

**Model Answer**:
"Let me trace the complete flow:

**1. User Input (Frontend)**:

```
User types: "What is the Indo-Norwegian program?"
→ React component captures input
→ Zustand store updates chat state
→ Axios sends POST to /api/chat/query
```

**2. API Layer (Backend)**:

```
FastAPI receives request
→ JWT middleware validates token
→ Extracts user role and institution
→ Calls RAG agent with user context
```

**3. RAG Agent (AI Layer)**:

```
Agent receives query
→ Decides to use search_documents_lazy tool
→ Tool checks for unembed documents
```

**4. Lazy Embedding (If Needed)**:

```
Query DocumentMetadata for unembed docs
→ Rank by BM25 (metadata: title, keywords, summary)
→ Select top 3 most relevant
→ Chunk text (adaptive chunking with overlap)
→ Generate embeddings (BGE-M3, 1024-dim)
→ Store in document_embeddings table
```

**5. Vector Search (pgvector)**:

```
Generate query embedding
→ SQL query with role-based filters:
   - visibility_level = 'public' OR
   - (visibility_level = 'institution_only' AND institution_id = user.institution_id)
   - AND approval_status = 'approved'
→ ORDER BY embedding <=> query_embedding (cosine distance)
→ LIMIT 10
```

**6. Hybrid Search (Optional)**:

```
Combine vector results (70%) + BM25 keyword results (30%)
→ Merge and rerank by weighted scores
```

**7. Reranking (LLM)**:

```
Send top 10 chunks to LLM
→ LLM ranks by relevance to query
→ Return top 5
```

**8. Answer Generation**:

```
Build prompt with context chunks
→ LLM generates answer (Llama 3.3 70B, temp=0.1)
→ Extract citations [Document ID: X, Chunk: Y]
→ Calculate confidence score
```

**9. Response (Backend → Frontend)**:

```
Format response with answer, citations, confidence
→ Return JSON to frontend
→ React displays answer with clickable citations
→ Update chat history in database
```

**Total Time**: 4-7 seconds (cached) or 12-19 seconds (first time with embedding)"

**Follow-up Q**: "Where are the bottlenecks?"
**Answer**: "Three main bottlenecks:

1. **Embedding Generation**: 5-10s per document (solved by lazy embedding)
2. **Vector Search**: 2-3s for 10K+ vectors (using HNSW index for optimization)
3. **LLM Response**: 3-5s (could implement streaming for better UX)

For scaling to 1M documents, I'd implement:

- Quantization (reduce 1024-dim to 256-dim)
- Separate vector DB (Pinecone/Weaviate)
- Sharding by institution
- Caching popular queries"

---

### Q5: "Why did you choose this architecture? What alternatives did you consider?"

**Model Answer**:
"I chose a **monolithic backend with microservice-like separation** for several reasons:

**Current Architecture**:

- Single FastAPI application
- Modular routers (auth, documents, chat, scraping)
- Shared database (PostgreSQL)
- Separate AI agent modules

**Why This Approach**:

1. **Simplicity**: Easier to develop and deploy
2. **Performance**: No network overhead between services
3. **Transactions**: ACID guarantees across operations
4. **Cost**: Single server vs multiple containers
5. **Scale**: Sufficient for 10K users, 100K documents

**Alternatives Considered**:

**1. Microservices Architecture**:

```
API Gateway → Auth Service
            → Document Service
            → RAG Service
            → Scraping Service
```

- **Pros**: Independent scaling, fault isolation
- **Cons**: Network latency, distributed transactions, more complex
- **Rejected**: Overkill for current scale

**2. Serverless (AWS Lambda)**:

```
API Gateway → Lambda Functions → DynamoDB
```

- **Pros**: Auto-scaling, pay-per-use
- **Cons**: Cold starts, vendor lock-in, stateless
- **Rejected**: RAG requires stateful connections (embeddings, LLM)

**3. Event-Driven (Message Queue)**:

```
API → RabbitMQ → Workers → Database
```

- **Pros**: Async processing, better for long tasks
- **Cons**: More infrastructure, eventual consistency
- **Partially Adopted**: Using background tasks for scraping

**When I'd Switch**:

- **>100K users**: Microservices for independent scaling
- **>1M documents**: Separate vector DB service
- **Real-time collaboration**: Event-driven with WebSockets"

---

### Q6: "How did you design your database schema? Walk me through your thought process."

**Model Answer**:
"I used a **normalized relational schema** with strategic denormalization for performance. Let me explain the key design decisions:

**1. Core Entities**:

```
Users ← Documents ← DocumentMetadata
  ↓         ↓
Institutions  DocumentFamilies
```

**2. Users Table Design**:

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,  -- bcrypt, not plaintext
    role VARCHAR(50) NOT NULL,
    institution_id INTEGER REFERENCES institutions(id),
    approved BOOLEAN DEFAULT FALSE,
    email_verified BOOLEAN DEFAULT FALSE
);
```

**Why separate approved and email_verified?**

- Email verification is automatic (user clicks link)
- Approval is manual (admin reviews)
- Allows two-step registration for security

**3. Documents Table Design**:

```sql
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(500),
    s3_url VARCHAR(1000),
    extracted_text TEXT,

    -- Versioning
    document_family_id INTEGER REFERENCES document_families(id),
    version_number VARCHAR(20) DEFAULT '1.0',
    is_latest_version BOOLEAN DEFAULT TRUE,
    content_hash VARCHAR(64),  -- SHA256 for deduplication

    -- Access Control
    visibility_level VARCHAR(50) DEFAULT 'public',
    institution_id INTEGER,
    approval_status VARCHAR(50) DEFAULT 'draft'
);
```

**Why content_hash?**

- Deduplication: Detect same file with different names
- Integrity: Verify file hasn't been tampered
- SHA256: Industry standard, collision-resistant

**4. Document Embeddings (Denormalized)**:

```sql
CREATE TABLE document_embeddings (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id),
    chunk_index INTEGER,
    chunk_text TEXT,
    embedding VECTOR(1024),

    -- Denormalized for performance
    visibility_level VARCHAR(50),  -- Copied from documents
    institution_id INTEGER,        -- Copied from documents
    approval_status VARCHAR(50)    -- Copied from documents
);
```

**Why denormalize visibility/institution/approval?**

- **Performance**: Avoid joins during vector search (2-3s → <1s)
- **Security**: Filter at vector level, not post-processing
- **Trade-off**: Data duplication vs speed (speed wins for RAG)

**5. Indexes Strategy**:

```sql
-- Composite index for common query pattern
CREATE INDEX idx_doc_visibility_institution
ON documents(visibility_level, institution_id);

-- Partial index for most common case
CREATE INDEX idx_approved_docs ON documents(approval_status)
WHERE approval_status = 'approved';

-- Vector similarity index
CREATE INDEX idx_embedding_vector ON document_embeddings
USING hnsw (embedding vector_cosine_ops);
```

**Why composite index on (visibility, institution)?**

- Most queries filter by both
- Single index lookup vs two separate lookups
- Trade-off: Larger index size vs faster queries

**6. Foreign Key Decisions**:

```sql
-- Preserve document if uploader deleted
uploader_id INTEGER REFERENCES users(id) ON DELETE SET NULL

-- Delete embeddings if document deleted
document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE
```

**Why SET NULL vs CASCADE?**

- **SET NULL**: Preserve audit trail (documents exist even if user deleted)
- **CASCADE**: Cleanup (embeddings are useless without document)

**Normalization Trade-offs**:

- **Normalized**: users, documents, metadata (separate tables)
- **Denormalized**: embeddings (copy visibility for performance)
- **Rule**: Normalize for writes, denormalize for reads"

**Follow-up Q**: "How would you handle 10 million documents?"
**Answer**: "Three strategies:

1. **Partitioning**: Partition documents by institution_id (each institution is separate partition)
2. **Archiving**: Move old documents (>5 years) to archive table
3. **Sharding**: Separate databases per region/ministry
4. **Read Replicas**: Separate read/write databases"

---

## Technology Stack Questions

### Q7: "Why did you choose FastAPI over Flask or Django?"

**Model Answer**:
"I chose FastAPI for four key reasons:

**1. Performance (Async Support)**:

```python
# FastAPI - Async (handles 1000 concurrent requests)
@app.get("/documents")
async def get_documents():
    documents = await db.query(Document).all()
    return documents

# Flask - Sync (blocks on each request)
@app.route("/documents")
def get_documents():
    documents = db.query(Document).all()  # Blocks
    return documents
```

- FastAPI is 3x faster than Flask for I/O-bound operations
- Critical for RAG system (multiple API calls: embeddings, LLM, database)

**2. Type Safety (Pydantic Validation)**:

```python
class DocumentUpload(BaseModel):
    filename: str
    visibility_level: Literal["public", "institution_only", "restricted"]
    institution_id: Optional[int] = None

@app.post("/upload")
def upload(data: DocumentUpload):  # Auto-validated
    # If data is invalid, FastAPI returns 422 automatically
    pass
```

- Prevents bugs at runtime
- Auto-generated API docs with schemas

**3. Auto-Generated Documentation**:

- Swagger UI at /docs (interactive testing)
- ReDoc at /redoc (beautiful docs)
- No manual documentation needed

**4. Modern Python Features**:

- Type hints (Python 3.7+)
- Async/await (Python 3.5+)
- Dependency injection

**Why Not Django?**:

- **Too Heavy**: Django ORM, admin panel, templates (don't need)
- **Slower**: Synchronous by default
- **Opinionated**: Harder to customize
- **Use Case**: Django is better for traditional web apps with forms/templates

**Why Not Flask?**:

- **No Async**: Blocks on I/O operations
- **No Validation**: Manual validation with marshmallow
- **No Docs**: Manual API documentation
- **Use Case**: Flask is better for simple APIs or microservices

**Trade-offs**:

- ✅ FastAPI: Fast, modern, great docs
- ❌ FastAPI: Smaller ecosystem, less mature than Django

**When I'd Use Django**: Admin-heavy application with built-in user management
**When I'd Use Flask**: Simple microservice with minimal dependencies"

---

### Q8: "Why PostgreSQL over MongoDB or MySQL?"

**Model Answer**:
"I chose PostgreSQL for three critical reasons:

**1. ACID Transactions (Data Integrity)**:

```python
# Scenario: Upload document and create metadata atomically
try:
    document = Document(...)
    db.add(document)
    db.flush()  # Get document.id

    metadata = DocumentMetadata(document_id=document.id, ...)
    db.add(metadata)

    db.commit()  # Both succeed or both fail
except:
    db.rollback()  # Automatic rollback
```

- MongoDB doesn't guarantee ACID across collections
- Critical for document upload (file + metadata must be consistent)

**2. Complex Relationships**:

```sql
-- Get all documents from user's institution with approval status
SELECT d.*, m.title, u.name as uploader
FROM documents d
JOIN document_metadata m ON d.id = m.document_id
JOIN users u ON d.uploader_id = u.id
WHERE d.institution_id = ?
  AND d.approval_status = 'approved'
```

- PostgreSQL: Efficient joins
- MongoDB: Multiple queries or embedded documents (denormalization)

**3. pgvector Extension (Vector Search)**:

```sql
-- Vector similarity search with filters
SELECT * FROM document_embeddings
WHERE visibility_level = 'public'
  AND approval_status = 'approved'
ORDER BY embedding <=> query_embedding
LIMIT 10;
```

- No need for separate vector database (Pinecone, Weaviate)
- Single database for everything (simpler architecture)

**Why Not MongoDB?**:

- **No Joins**: Requires denormalization or multiple queries
- **No ACID**: Eventual consistency across collections
- **No pgvector**: Would need separate vector DB
- **Use Case**: MongoDB is better for flexible schemas, high write throughput

**Why Not MySQL?**:

- **No pgvector**: No vector search support
- **JSON Support**: PostgreSQL has better JSONB support
- **Extensions**: PostgreSQL has richer extension ecosystem
- **Use Case**: MySQL is better for simple CRUD apps

**Trade-offs**:

- ✅ PostgreSQL: ACID, joins, pgvector, mature
- ❌ PostgreSQL: Harder to scale horizontally than MongoDB

**When I'd Use MongoDB**:

- Flexible schema (e.g., user-generated content with varying fields)
- High write throughput (e.g., logging, analytics)
- Horizontal scaling (sharding built-in)

**When I'd Use MySQL**:

- Simple CRUD application
- Team familiar with MySQL
- No need for advanced features (JSONB, pgvector)"

---
