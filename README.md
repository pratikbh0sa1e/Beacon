<div align="center">

# BEACON

**Government Policy Intelligence Platform**

Retrieve, understand, compare, audit, and track amendments across government policy documents — built for the Ministry of Education (MoE) and higher-education institutions.

[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?logo=postgresql&logoColor=white)](https://github.com/pgvector/pgvector)
[![Gemini](https://img.shields.io/badge/LLM-Gemini%203.5%20Flash%20Lite-8E75B2?logo=google&logoColor=white)](https://ai.google.dev/)
[![Status](https://img.shields.io/badge/status-active-brightgreen)]()

[Quick Start](#-quick-start) · [Architecture](#-architecture) · [Features](#-features) · [API](#-api-overview) · [Database Schema](docs/DATABASE_SCHEMA.md) · [Docs](#-documentation)

</div>

---

## Overview

BEACON turns large collections of government circulars, notifications, acts, and amendments into a searchable, citation-backed, role-governed knowledge base.

It runs in **cloud-only mode** out of the box (no local GPU required) using **Google Gemini** (`gemini-3.5-flash-lite`) for reasoning, reranking, metadata extraction, and multimodal OCR fallback, paired with **PostgreSQL + pgvector** (`HNSW` + `GIN tsvector`) and **Reciprocal Rank Fusion (RRF)** hybrid search.

---

## Features

| Area | Capabilities |
| :--- | :--- |
| **Hybrid RAG & ReAct Agent** | RRF hybrid search combining pgvector cosine (`HNSW`) + PostgreSQL full-text (`GIN tsvector`), lazy on-demand embeddings, inline source citations, Markdown streaming, `ContextVar`-isolated RBAC. |
| **Bitemporal Amendments & Versioning** | Tracks `issued_date`, `effective_from`, `effective_to`, `circular_number`, `doc_nature` (`PRINCIPAL`, `AMENDMENT`, `CORRIGENDUM`, `REPEAL_ORDER`, etc.), clause-level parsing (`document_clauses`), relation graph (`document_relations`), and Indian gazette amendment extraction. |
| **4-Tier Deduplication** | Binary SHA-256 (`binary_sha256`), normalized text SHA-256 (`content_hash`), 64-bit SimHash LSH (`document_lsh_buckets`), and family-level single-latest constraints (`uq_documents_family_single_latest`). |
| **Hardened Web Scraping** | Automatic pagination (`rel="next"` → query params → strict `/page/N/` → semantic `next`), single-fetch soup reuse, query-string & embedded PDF discovery (`<a>`, `<iframe>`, `<embed>`, `<object>`, `data-pdf`), `HEAD`/streaming `GET` MIME verification, `robots.txt` compliance, `429`/`5xx` retry with backoff, URL canonicalization, and canonical/content-hash loop guards. |
| **OCR & Multilingual Input** | PDF text extraction with `PyMuPDF`, Hindi/Devanagari scoring, **Gemini multimodal OCR fallback** when Vision API is unavailable, and Google Speech-to-Text voice queries. |
| **Policy Analysis Tools** | Side-by-side policy comparison, deterministic conflict detection, and compliance checks. |
| **Security & Sessions** | JWT auth honoring `ACCESS_TOKEN_EXPIRE_MINUTES`, unified session storage with live expiry countdown & cross-tab logout, rate-limiting middleware, SSRF URL validation, bounded SQLAlchemy `QueuePool`, strict RBAC (`developer` → `ministry_admin` → `university_admin` → `document_officer` → `student`). |
| **Observability** | System Health dashboard with live **Supabase S3 storage** usage/limit/visibility endpoint (`GET /storage/health`), audit logs, and slow-request logging. |
| **Modern Frontend** | React 18 + Vite + TailwindCSS + shadcn/ui with an *Editorial Civic-Tech* design system (`Instrument Sans` / `Inter` / `JetBrains Mono`), `CommandPalette`, grouped sidebar, `prefers-reduced-motion`, and staggered shimmer skeleton loaders. |

---

## Architecture

```mermaid
flowchart LR
    UI["React 18 + Vite\n(Vercel)"] --> API["FastAPI Backend\n(Render)"]
    API --> AUTH["JWT + RBAC + Rate Limit"]
    API --> RAG["ReAct PolicyRAGAgent\n(Gemini 3.5 Flash Lite)"]
    API --> SCRAPE["Hardened Scraper\n+ PaginationEngine"]
    API --> AMEND["Clause Parser +\nAmendment Extractor"]
    RAG --> DB[("Supabase PostgreSQL\npgvector HNSW + GIN tsvector")]
    AMEND --> DB
    SCRAPE --> DEDUP["4-Tier Deduplicator\n(SHA-256 / SimHash LSH)"]
    DEDUP --> DB
    API --> S3["Supabase Storage\n(Docs Bucket)"]
    API --> REDIS["Upstash Redis\n(Cache)"]
```

### Tech Stack

- **Backend:** FastAPI, SQLAlchemy 1.4, Alembic, PostgreSQL + `pgvector`, Redis (`fastapi-cache2`)
- **AI / Retrieval:** Google Gemini (`gemini-3.5-flash-lite` via `GEMINI_MODEL`), Gemini embeddings (`1024`-dim padded), LangChain / LangGraph, BM25 + pgvector RRF
- **Scraping:** `requests`, `BeautifulSoup4`, stdlib `urllib.robotparser`, `content_fingerprint` (canonical URLs + 64-bit SimHash)
- **Frontend:** React 18, Vite, TailwindCSS, shadcn/ui, Zustand, Framer Motion, React Router v6, Axios
- **Deployment:** Vercel (frontend), Render (backend, cloud-only slug **~560–710 MB**), Supabase (DB + S3 storage), Upstash (Redis)

---

## Quick Start

### Prerequisites

- Python `3.11+`
- Node.js `18+`
- PostgreSQL `15+` with `pgvector` (or a Supabase project)
- Google Gemini API key

### 1. Clone & install backend

```bash
git clone https://github.com/pratikbh0sa1e/Beacon.git
cd Beacon

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

> **Note:** `requirements.txt` is optimized for cloud-only deployment (heavy local ML packages like `torch` and `transformers` are commented out).

### 2. Configure environment

Create a `.env` file in the repository root:

```env
# Database (Supabase / PostgreSQL)
DATABASE_HOSTNAME=your-db-host
DATABASE_PORT=5432
DATABASE_NAME=postgres
DATABASE_USERNAME=your-username
DATABASE_PASSWORD=your-password

# Supabase Storage
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-key
SUPABASE_BUCKET_NAME=Docs

# AI / Cloud-only mode
CLOUD_ONLY_MODE=true
GOOGLE_API_KEY=your-google-api-key
GEMINI_MODEL=gemini-3.5-flash-lite
RERANKER_PROVIDER=gemini

# Authentication
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# CORS / Frontend
FRONTEND_URL=http://localhost:5173

# Optional: Redis & SMTP
REDIS_URL=redis://localhost:6379
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@gmail.com
FROM_NAME=BEACON System
```

### 3. Run migrations & start backend

```bash
alembic upgrade head
python backend/init_developer.py
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Interactive OpenAPI docs: `http://localhost:8000/docs`

### 4. Start frontend

```bash
cd frontend
npm install
echo "VITE_API_BASE_URL=http://localhost:8000" > .env
npm run dev
```

Frontend runs at `http://localhost:5173`.

---

## Roles & Access Control

| Capability | `developer` | `ministry_admin` | `university_admin` | `document_officer` | `student` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Browse documents | All | Restricted+ | Institution | Institution | Public |
| Upload documents | ✅ | Auto-approved | Needs approval | Needs approval | ❌ |
| Approve / reject | ✅ | ✅ | Institution | ❌ | ❌ |
| Manage institutions & users | ✅ | Limited | Institution | ❌ | ❌ |
| Analytics & audit logs | ✅ | ✅ | Institution | ❌ | ❌ |
| System & storage health | ✅ | ❌ | ❌ | ❌ | ❌ |

---

## API Overview

| Domain | Endpoints |
| :--- | :--- |
| **Auth** | `POST /auth/register`, `POST /auth/login`, `POST /auth/verify-email/{token}`, `GET /auth/me` |
| **Documents** | `POST /documents/upload`, `GET /documents/list`, `GET /documents/{id}`, `GET /documents/{id}/download`, `DELETE /documents/{id}` |
| **Amendments** | Clause & bitemporal amendment endpoints (`backend/routers/amendment_router.py`) |
| **Approvals** | `GET /approvals/pending`, `POST /approvals/{id}/approve`, `POST /approvals/{id}/reject` |
| **Chat & Voice** | `POST /chat/query`, `POST /voice/query`, `GET /chat/sessions` |
| **Web Scraping** | Admin-protected source management, pagination scraping, and scraping logs |
| **Health** | `GET /health`, `GET /storage/health` (live Supabase bucket usage, limit, and visibility) |
| **Notifications & Analytics** | `/notifications/*`, `/analytics/*`, `/audit/*` |

Full live reference is served at `/docs` when the backend is running.

---

## Project Structure

```text
Beacon/
├── Agent/
│   ├── amendments/          # Clause parser & Indian gazette amendment extractor
│   ├── chunking/            # Adaptive chunker with contextual headers
│   ├── dedup/               # 4-tier deduplication (SHA-256 + SimHash LSH)
│   ├── document_families/   # Family grouping & version management
│   ├── embeddings/          # Gemini cloud embeddings (1024-dim)
│   ├── lazy_rag/            # On-demand embedding pipeline
│   ├── metadata/            # Metadata extractor, classifier & Gemini reranker
│   ├── rag_agent/           # ReAct PolicyRAGAgent (ContextVar RBAC)
│   ├── retrieval/           # RRF hybrid retriever (pgvector + BM25)
│   ├── tools/               # Comparison, compliance & conflict detection
│   ├── vector_store/        # pgvector store + RRF SQL search
│   └── web_scraping/        # Hardened scraper, PaginationEngine, RobotsChecker, fingerprints
├── backend/
│   ├── routers/             # FastAPI routers (auth, docs, amendments, chat, scraping, etc.)
│   ├── utils/               # OCR fallback, SSRF validator, rate limiter, cache keys, storage
│   ├── database.py          # SQLAlchemy models & bounded QueuePool
│   └── main.py              # App entry point, CORS, health & /storage/health
├── frontend/
│   └── src/                 # React 18 + Tailwind + shadcn/ui (CommandPalette, Skeletons, pages)
├── alembic/                 # Database migrations
├── docs/                    # Architecture, phase docs & DATABASE_SCHEMA.md
├── scripts/                 # Maintenance & migration helpers
├── tests/                   # Test suite
└── requirements.txt         # Cloud-optimized backend dependencies
```

---

## Documentation

All project documentation lives under [`docs/`](docs/):

- [`docs/DATABASE_SCHEMA.md`](docs/DATABASE_SCHEMA.md) — Exact live PostgreSQL schema snapshot (32 tables, columns, types, constraints, and indexes)
- Architecture, phase guides, and deployment notes in [`docs/`](docs/)

---

## Testing & Verification

```bash
# Run test suite
pytest

# Verify frontend production build
cd frontend && npm run build
```

---

## Recent Highlights

- **Hardened scraping & pagination:** Single-fetch soup reuse, query-string/embed PDF discovery, `HEAD`/streaming `GET` header check, `robots.txt` compliance, `429`/`5xx` retry backoff, cross-page deduplication, and `<link rel="canonical">` / content-hash loop guards.
- **Database schema cleanup:** Backfilled `source_url` (`352/352`), `content_hash` (`352/352`), and `effective_from` (`239/239`); removed dead `documents.family_id`, `documents.scraped_from_url`, `documents.file_hash` and 7 redundant indexes; fixed 4 runtime bugs referencing removed `Document` attributes.
- **Bitemporal amendments & 4-tier dedup:** Added `document_relations`, `document_clauses`, `clause_amendments`, `document_lsh_buckets`, `HNSW` cosine index, and `GIN tsvector` full-text index.
- **OCR & LLM migration:** Migrated from deprecated `gemini-2.5-flash` to `gemini-3.5-flash-lite` with multimodal OCR fallback when Vision API returns `403`.
- **Auth & observability:** Unified session storage with live expiry sync and cross-tab logout; added live Supabase S3 storage usage card in System Health.
- **Frontend modernization:** Editorial Civic-Tech redesign with `CommandPalette`, responsive grouped sidebar, staggered shimmer skeleton loaders across 11 pages, and `prefers-reduced-motion`.

---

<div align="center">

Built for Government Policy Intelligence · Repository: [pratikbh0sa1e/Beacon](https://github.com/pratikbh0sa1e/Beacon)

</div>
