# BEACON — Live PostgreSQL Database Schema

> **Generated directly from live Supabase PostgreSQL (`public` schema).**
> Total tables: **32**

## Legacy / Duplicate Column Reference Audit (Codebase Check)

| Column | Live DB Rows Populated | Codebase Refs (`.col`) | Verdict |
| :--- | ---: | ---: | :--- |
| **`documents.family_id`** | **`0 / 355`** | `0` *(the 1 hit is `DocumentClause.family_id` in `amendment_router.py`)* | **Safe to drop** (and its 2 dead indexes) once removed from ORM |
| **`documents.file_hash`** | **`239 / 355`** | **`0`** | **Legacy** — backfill any missing into `content_hash`, then safe to drop |
| **`documents.scraped_from_url`** | **`239 / 355`** | `2` (`enhanced_web_scraping_router.py`, `migrate_existing_documents_to_families.py`) | **STILL NEEDED until migrated** — backfill `source_url = COALESCE(source_url, scraped_from_url)` and update those 2 files first |
| **`documents.version_date`** | **`239 / 355`** | `4` (`populate_version_dates.py`) | **Keep or migrate** to `effective_from` after updating `populate_version_dates.py` |
| **`documents.effective_from`** | **`0 / 355`** | `8` (`deduplicator.py`, `amendment_router.py`) | **Active bitemporal column** — ready to backfill from `version_date` |
| **`documents.source_url`** | **`113 / 355`** | `18` (`family_manager.py`, `family_aware_retriever.py`, `document_identity_manager.py`, `enhanced_processor.py`, `amendment_router.py`) | **Active canonical URL column** |

## Table Summary

| Table | Columns | Approx Rows | Indexes |
| :--- | ---: | ---: | ---: |
| [`alembic_version`](#alembic-version) | 1 | 1 | 1 |
| [`audit_logs`](#audit-logs) | 5 | 50 | 4 |
| [`bookmarks`](#bookmarks) | 4 | 10 | 4 |
| [`chat_messages`](#chat-messages) | 7 | 32 | 5 |
| [`chat_sessions`](#chat-sessions) | 6 | 9 | 5 |
| [`clause_amendments`](#clause-amendments) | 10 | 0 | 4 |
| [`document_amendments`](#document-amendments) | 10 | 0 | 7 |
| [`document_chat_messages`](#document-chat-messages) | 10 | 45 | 8 |
| [`document_chat_participants`](#document-chat-participants) | 6 | 19 | 3 |
| [`document_chunks`](#document-chunks) | 8 | 2909 | 4 |
| [`document_clauses`](#document-clauses) | 14 | 0 | 9 |
| [`document_embeddings`](#document-embeddings) | 14 | 4228 | 14 |
| [`document_families`](#document-families) | 7 | 114 | 3 |
| [`document_lsh_buckets`](#document-lsh-buckets) | 3 | 0 | 2 |
| [`document_metadata`](#document-metadata) | 18 | 352 | 12 |
| [`document_relations`](#document-relations) | 12 | 0 | 8 |
| [`documents`](#documents) | 45 | 355 | 30 |
| [`external_data_sources`](#external-data-sources) | 36 | 0 | 8 |
| [`institutions`](#institutions) | 8 | 6 | 5 |
| [`notifications`](#notifications) | 13 | 0 | 6 |
| [`ocr_results`](#ocr-results) | 19 | 0 | 8 |
| [`review_queue`](#review-queue) | 11 | 0 | 7 |
| [`scraped_document_tracker`](#scraped-document-tracker) | 10 | 109 | 8 |
| [`scraped_documents`](#scraped-documents) | 11 | 0 | 10 |
| [`scraper_logs`](#scraper-logs) | 12 | 48 | 7 |
| [`scraping_jobs`](#scraping-jobs) | 30 | 62 | 7 |
| [`source_health_metrics`](#source-health-metrics) | 13 | 3 | 6 |
| [`sync_logs`](#sync-logs) | 11 | 0 | 3 |
| [`user_notes`](#user-notes) | 10 | 4 | 7 |
| [`users`](#users) | 12 | 4 | 7 |
| [`web_scraping_logs`](#web-scraping-logs) | 12 | 27 | 6 |
| [`web_scraping_sources`](#web-scraping-sources) | 32 | 11 | 8 |

---

## `alembic_version`

- **Rows:** `1` | **Columns:** `1` | **Indexes:** `1`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `version_num` | `VARCHAR(32)` | NO | — | PK |

```sql
CREATE TABLE IF NOT EXISTS public."alembic_version" (
    "version_num" VARCHAR(32) NOT NULL,
    PRIMARY KEY ("version_num")
);
CREATE UNIQUE INDEX alembic_version_pkc ON public.alembic_version USING btree (version_num);
```

## `audit_logs`

- **Rows:** `50` | **Columns:** `5` | **Indexes:** `4`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('audit_logs_id_seq'::regclass)` | PK |
| `user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `action` | `VARCHAR(100)` | NO | — | — |
| `action_metadata` | `JSONB` | YES | — | — |
| `timestamp` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."audit_logs" (
    "id" INTEGER NOT NULL DEFAULT nextval('audit_logs_id_seq'::regclass),
    "user_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "action" VARCHAR(100) NOT NULL,
    "action_metadata" JSONB,
    "timestamp" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX ix_audit_logs_action ON public.audit_logs USING btree (action);
CREATE INDEX ix_audit_logs_id ON public.audit_logs USING btree (id);
CREATE INDEX ix_audit_logs_timestamp ON public.audit_logs USING btree ("timestamp");
```

## `bookmarks`

- **Rows:** `10` | **Columns:** `4` | **Indexes:** `4`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('bookmarks_id_seq'::regclass)` | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users(id) ON DELETE CASCADE` |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."bookmarks" (
    "id" INTEGER NOT NULL DEFAULT nextval('bookmarks_id_seq'::regclass),
    "user_id" INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "created_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_bookmarks_user_created ON public.bookmarks USING btree (user_id, created_at);
CREATE INDEX ix_bookmarks_id ON public.bookmarks USING btree (id);
CREATE UNIQUE INDEX unique_user_document_bookmark ON public.bookmarks USING btree (user_id, document_id);
```

## `chat_messages`

- **Rows:** `32` | **Columns:** `7` | **Indexes:** `5`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('chat_messages_id_seq'::regclass)` | PK |
| `session_id` | `INTEGER` | NO | — | FK → `chat_sessions(id) ON DELETE CASCADE` |
| `role` | `VARCHAR(20)` | NO | — | — |
| `content` | `TEXT` | NO | — | — |
| `citations` | `JSONB` | YES | — | — |
| `confidence` | `INTEGER` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."chat_messages" (
    "id" INTEGER NOT NULL DEFAULT nextval('chat_messages_id_seq'::regclass),
    "session_id" INTEGER NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    "role" VARCHAR(20) NOT NULL,
    "content" TEXT NOT NULL,
    "citations" JSONB,
    "confidence" INTEGER,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_chat_messages_session_created ON public.chat_messages USING btree (session_id, created_at);
CREATE INDEX ix_chat_messages_created_at ON public.chat_messages USING btree (created_at);
CREATE INDEX ix_chat_messages_id ON public.chat_messages USING btree (id);
CREATE INDEX ix_chat_messages_session_id ON public.chat_messages USING btree (session_id);
```

## `chat_sessions`

- **Rows:** `9` | **Columns:** `6` | **Indexes:** `5`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('chat_sessions_id_seq'::regclass)` | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users(id) ON DELETE CASCADE` |
| `title` | `VARCHAR(200)` | NO | — | — |
| `thread_id` | `VARCHAR(100)` | NO | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."chat_sessions" (
    "id" INTEGER NOT NULL DEFAULT nextval('chat_sessions_id_seq'::regclass),
    "user_id" INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    "title" VARCHAR(200) NOT NULL,
    "thread_id" VARCHAR(100) NOT NULL,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX ix_chat_sessions_id ON public.chat_sessions USING btree (id);
CREATE UNIQUE INDEX ix_chat_sessions_thread_id ON public.chat_sessions USING btree (thread_id);
CREATE INDEX ix_chat_sessions_updated_at ON public.chat_sessions USING btree (updated_at);
CREATE INDEX ix_chat_sessions_user_id ON public.chat_sessions USING btree (user_id);
```

## `clause_amendments`

- **Rows:** `0` | **Columns:** `10` | **Indexes:** `4`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('clause_amendments_id_seq'::regclass)` | PK |
| `relation_id` | `INTEGER` | NO | — | FK → `document_relations(id) ON DELETE CASCADE` |
| `target_clause_id` | `INTEGER` | YES | — | FK → `document_clauses(id) ON DELETE SET NULL` |
| `target_clause_ref` | `VARCHAR(200)` | YES | — | — |
| `action_type` | `VARCHAR(30)` | NO | — | — |
| `old_text` | `TEXT` | YES | — | — |
| `new_text` | `TEXT` | YES | — | — |
| `impact_summary` | `TEXT` | YES | — | — |
| `old_text_verified` | `BOOLEAN` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."clause_amendments" (
    "id" INTEGER NOT NULL DEFAULT nextval('clause_amendments_id_seq'::regclass),
    "relation_id" INTEGER NOT NULL REFERENCES document_relations(id) ON DELETE CASCADE,
    "target_clause_id" INTEGER REFERENCES document_clauses(id) ON DELETE SET NULL,
    "target_clause_ref" VARCHAR(200),
    "action_type" VARCHAR(30) NOT NULL,
    "old_text" TEXT,
    "new_text" TEXT,
    "impact_summary" TEXT,
    "old_text_verified" BOOLEAN,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    PRIMARY KEY ("id")
);
CREATE INDEX ix_clause_amendments_id ON public.clause_amendments USING btree (id);
CREATE INDEX ix_clause_amendments_relation_id ON public.clause_amendments USING btree (relation_id);
CREATE INDEX ix_clause_amendments_target_clause_id ON public.clause_amendments USING btree (target_clause_id);
```

## `document_amendments`

- **Rows:** `0` | **Columns:** `10` | **Indexes:** `7`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_amendments_id_seq'::regclass)` | PK |
| `parent_document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `amendment_document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `amendment_type` | `VARCHAR(50)` | NO | — | — |
| `amendment_date` | `DATE` | YES | — | — |
| `amendment_sections` | `JSONB` | YES | — | — |
| `detected_by` | `VARCHAR(50)` | NO | `'manual'::character varying` | — |
| `confidence_score` | `DOUBLE PRECISION` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `created_by_user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |

```sql
CREATE TABLE IF NOT EXISTS public."document_amendments" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_amendments_id_seq'::regclass),
    "parent_document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "amendment_document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "amendment_type" VARCHAR(50) NOT NULL,
    "amendment_date" DATE,
    "amendment_sections" JSONB,
    "detected_by" VARCHAR(50) NOT NULL DEFAULT 'manual'::character varying,
    "confidence_score" DOUBLE PRECISION,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "created_by_user_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_amendments_amendment ON public.document_amendments USING btree (amendment_document_id);
CREATE INDEX idx_amendments_confidence ON public.document_amendments USING btree (confidence_score);
CREATE INDEX idx_amendments_date ON public.document_amendments USING btree (amendment_date);
CREATE INDEX idx_amendments_parent ON public.document_amendments USING btree (parent_document_id);
CREATE INDEX idx_amendments_type ON public.document_amendments USING btree (amendment_type);
CREATE UNIQUE INDEX unique_amendment ON public.document_amendments USING btree (parent_document_id, amendment_document_id);
```

## `document_chat_messages`

- **Rows:** `45` | **Columns:** `10` | **Indexes:** `8`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_chat_messages_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE CASCADE` |
| `content` | `TEXT` | NO | — | — |
| `parent_message_id` | `INTEGER` | YES | — | FK → `document_chat_messages(id) ON DELETE SET NULL` |
| `message_type` | `VARCHAR(20)` | NO | `'user'::character varying` | — |
| `citations` | `JSONB` | YES | — | — |
| `mentioned_user_ids` | `int4[]` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."document_chat_messages" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_chat_messages_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "user_id" INTEGER REFERENCES users(id) ON DELETE CASCADE,
    "content" TEXT NOT NULL,
    "parent_message_id" INTEGER REFERENCES document_chat_messages(id) ON DELETE SET NULL,
    "message_type" VARCHAR(20) NOT NULL DEFAULT 'user'::character varying,
    "citations" JSONB,
    "mentioned_user_ids" int4[],
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_doc_chat_messages_doc_created ON public.document_chat_messages USING btree (document_id, created_at);
CREATE INDEX idx_doc_chat_messages_user ON public.document_chat_messages USING btree (user_id);
CREATE INDEX ix_document_chat_messages_created_at ON public.document_chat_messages USING btree (created_at);
CREATE INDEX ix_document_chat_messages_document_id ON public.document_chat_messages USING btree (document_id);
CREATE INDEX ix_document_chat_messages_message_type ON public.document_chat_messages USING btree (message_type);
CREATE INDEX ix_document_chat_messages_parent_message_id ON public.document_chat_messages USING btree (parent_message_id);
CREATE INDEX ix_document_chat_messages_user_id ON public.document_chat_messages USING btree (user_id);
```

## `document_chat_participants`

- **Rows:** `19` | **Columns:** `6` | **Indexes:** `3`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_chat_participants_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `user_id` | `INTEGER` | NO | — | FK → `users(id) ON DELETE CASCADE` |
| `last_seen` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `is_active` | `BOOLEAN` | NO | `true` | — |
| `joined_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."document_chat_participants" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_chat_participants_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "user_id" INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    "last_seen" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "is_active" BOOLEAN NOT NULL DEFAULT true,
    "joined_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX ix_document_chat_participants_document_id ON public.document_chat_participants USING btree (document_id);
CREATE INDEX ix_document_chat_participants_user_id ON public.document_chat_participants USING btree (user_id);
```

## `document_chunks`

- **Rows:** `2909` | **Columns:** `8` | **Indexes:** `4`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_chunks_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `chunk_index` | `INTEGER` | NO | — | — |
| `chunk_text` | `TEXT` | NO | — | — |
| `section_title` | `VARCHAR(500)` | YES | — | — |
| `chunk_tokens` | `INTEGER` | YES | — | — |
| `page_number` | `INTEGER` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."document_chunks" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_chunks_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "chunk_index" INTEGER NOT NULL,
    "chunk_text" TEXT NOT NULL,
    "section_title" VARCHAR(500),
    "chunk_tokens" INTEGER,
    "page_number" INTEGER,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_chunks_document ON public.document_chunks USING btree (document_id);
CREATE INDEX idx_chunks_section ON public.document_chunks USING btree (section_title);
CREATE UNIQUE INDEX unique_doc_chunk ON public.document_chunks USING btree (document_id, chunk_index);
```

## `document_clauses`

- **Rows:** `0` | **Columns:** `14` | **Indexes:** `9`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_clauses_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `family_id` | `INTEGER` | YES | — | FK → `document_families(id) ON DELETE SET NULL` |
| `clause_key` | `VARCHAR(120)` | NO | — | — |
| `parent_clause_key` | `VARCHAR(120)` | YES | — | — |
| `clause_order` | `INTEGER` | NO | — | — |
| `heading` | `VARCHAR(500)` | YES | — | — |
| `content` | `TEXT` | NO | — | — |
| `valid_from` | `DATE` | YES | — | — |
| `valid_to` | `DATE` | YES | — | — |
| `tx_from` | `TIMESTAMP WITHOUT TIME ZONE` | NO | — | — |
| `tx_to` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `status` | `VARCHAR(30)` | NO | — | — |
| `amended_by_doc_id` | `INTEGER` | YES | — | FK → `documents(id) ON DELETE SET NULL` |

```sql
CREATE TABLE IF NOT EXISTS public."document_clauses" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_clauses_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "family_id" INTEGER REFERENCES document_families(id) ON DELETE SET NULL,
    "clause_key" VARCHAR(120) NOT NULL,
    "parent_clause_key" VARCHAR(120),
    "clause_order" INTEGER NOT NULL,
    "heading" VARCHAR(500),
    "content" TEXT NOT NULL,
    "valid_from" DATE,
    "valid_to" DATE,
    "tx_from" TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    "tx_to" TIMESTAMP WITHOUT TIME ZONE,
    "status" VARCHAR(30) NOT NULL,
    "amended_by_doc_id" INTEGER REFERENCES documents(id) ON DELETE SET NULL,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_doc_clause_family_key ON public.document_clauses USING btree (family_id, clause_key);
CREATE INDEX idx_doc_clause_validity ON public.document_clauses USING btree (family_id, valid_from, valid_to);
CREATE INDEX ix_document_clauses_clause_key ON public.document_clauses USING btree (clause_key);
CREATE INDEX ix_document_clauses_document_id ON public.document_clauses USING btree (document_id);
CREATE INDEX ix_document_clauses_family_id ON public.document_clauses USING btree (family_id);
CREATE INDEX ix_document_clauses_id ON public.document_clauses USING btree (id);
CREATE INDEX ix_document_clauses_status ON public.document_clauses USING btree (status);
CREATE INDEX ix_document_clauses_valid_from ON public.document_clauses USING btree (valid_from);
```

## `document_embeddings`

- **Rows:** `4228` | **Columns:** `14` | **Indexes:** `14`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_embeddings_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `chunk_index` | `INTEGER` | NO | — | — |
| `chunk_text` | `TEXT` | NO | — | — |
| `visibility_level` | `VARCHAR(50)` | NO | — | — |
| `institution_id` | `INTEGER` | YES | — | — |
| `approval_status` | `VARCHAR(50)` | NO | — | — |
| `chunk_metadata` | `JSONB` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `chunk_id` | `INTEGER` | YES | — | FK → `document_chunks(id) ON DELETE CASCADE` |
| `embedding` | `vector` | YES | — | — |
| `embedding_model` | `VARCHAR(128)` | YES | `'models/embedding-001'::character varying` | — |
| `search_vector` | `TSVECTOR` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."document_embeddings" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_embeddings_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "chunk_index" INTEGER NOT NULL,
    "chunk_text" TEXT NOT NULL,
    "visibility_level" VARCHAR(50) NOT NULL,
    "institution_id" INTEGER,
    "approval_status" VARCHAR(50) NOT NULL,
    "chunk_metadata" JSONB,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "chunk_id" INTEGER REFERENCES document_chunks(id) ON DELETE CASCADE,
    "embedding" vector,
    "embedding_model" VARCHAR(128) DEFAULT 'models/embedding-001'::character varying,
    "search_vector" TSVECTOR,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_approval_status ON public.document_embeddings USING btree (approval_status);
CREATE INDEX idx_doc_chunk ON public.document_embeddings USING btree (document_id, chunk_index);
CREATE INDEX idx_document_embeddings_hnsw_cosine ON public.document_embeddings USING hnsw (embedding vector_cosine_ops) WITH (m='16', ef_construction='64');
CREATE INDEX idx_document_embeddings_search_vector_gin ON public.document_embeddings USING gin (search_vector);
CREATE INDEX idx_document_embeddings_vector ON public.document_embeddings USING ivfflat (embedding vector_cosine_ops) WITH (lists='100');
CREATE INDEX idx_embeddings_chunk ON public.document_embeddings USING btree (chunk_id);
CREATE INDEX idx_embeddings_latest_approved ON public.document_embeddings USING btree (approval_status, visibility_level) WHERE ((approval_status)::text = 'approved'::text);
CREATE INDEX idx_visibility_institution ON public.document_embeddings USING btree (visibility_level, institution_id);
CREATE INDEX ix_document_embeddings_approval_status ON public.document_embeddings USING btree (approval_status);
CREATE INDEX ix_document_embeddings_document_id ON public.document_embeddings USING btree (document_id);
CREATE INDEX ix_document_embeddings_id ON public.document_embeddings USING btree (id);
CREATE INDEX ix_document_embeddings_institution_id ON public.document_embeddings USING btree (institution_id);
CREATE INDEX ix_document_embeddings_visibility_level ON public.document_embeddings USING btree (visibility_level);
```

## `document_families`

- **Rows:** `114` | **Columns:** `7` | **Indexes:** `3`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_families_id_seq'::regclass)` | PK |
| `canonical_title` | `VARCHAR(500)` | NO | — | — |
| `category` | `VARCHAR(100)` | YES | — | — |
| `ministry` | `VARCHAR(200)` | YES | — | — |
| `family_centroid_embedding` | `vector` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."document_families" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_families_id_seq'::regclass),
    "canonical_title" VARCHAR(500) NOT NULL,
    "category" VARCHAR(100),
    "ministry" VARCHAR(200),
    "family_centroid_embedding" vector,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_families_category ON public.document_families USING btree (category);
CREATE INDEX idx_families_ministry ON public.document_families USING btree (ministry);
```

## `document_lsh_buckets`

- **Rows:** `0` | **Columns:** `3` | **Indexes:** `2`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `band_id` | `SMALLINT` | NO | — | PK |
| `bucket_hash` | `INTEGER` | NO | — | PK |
| `document_id` | `INTEGER` | NO | — | PK, FK → `documents(id) ON DELETE CASCADE` |

```sql
CREATE TABLE IF NOT EXISTS public."document_lsh_buckets" (
    "band_id" SMALLINT NOT NULL,
    "bucket_hash" INTEGER NOT NULL,
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    PRIMARY KEY ("band_id", "bucket_hash", "document_id")
);
CREATE INDEX idx_lsh_lookup ON public.document_lsh_buckets USING btree (band_id, bucket_hash);
```

## `document_metadata`

- **Rows:** `352` | **Columns:** `18` | **Indexes:** `12`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_metadata_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `title` | `VARCHAR(500)` | YES | — | — |
| `department` | `VARCHAR(200)` | YES | — | — |
| `document_type` | `VARCHAR(100)` | YES | — | — |
| `date_published` | `DATE` | YES | — | — |
| `keywords` | `text[]` | YES | — | — |
| `summary` | `TEXT` | YES | — | — |
| `key_topics` | `text[]` | YES | — | — |
| `entities` | `JSONB` | YES | — | — |
| `embedding_status` | `VARCHAR(20)` | NO | `'uploaded'::character varying` | — |
| `metadata_status` | `VARCHAR(20)` | NO | `'processing'::character varying` | — |
| `last_accessed` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `access_count` | `INTEGER` | NO | `0` | — |
| `bm25_keywords` | `TEXT` | YES | — | — |
| `text_length` | `INTEGER` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."document_metadata" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_metadata_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "title" VARCHAR(500),
    "department" VARCHAR(200),
    "document_type" VARCHAR(100),
    "date_published" DATE,
    "keywords" text[],
    "summary" TEXT,
    "key_topics" text[],
    "entities" JSONB,
    "embedding_status" VARCHAR(20) NOT NULL DEFAULT 'uploaded'::character varying,
    "metadata_status" VARCHAR(20) NOT NULL DEFAULT 'processing'::character varying,
    "last_accessed" TIMESTAMP WITHOUT TIME ZONE,
    "access_count" INTEGER NOT NULL DEFAULT 0,
    "bm25_keywords" TEXT,
    "text_length" INTEGER,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE UNIQUE INDEX document_metadata_document_id_key ON public.document_metadata USING btree (document_id);
CREATE INDEX idx_meta_department ON public.document_metadata USING btree (department);
CREATE INDEX idx_meta_doc_type ON public.document_metadata USING btree (document_type);
CREATE INDEX idx_meta_embedding_status ON public.document_metadata USING btree (embedding_status);
CREATE INDEX idx_meta_metadata_status ON public.document_metadata USING btree (metadata_status);
CREATE INDEX idx_meta_updated_at ON public.document_metadata USING btree (updated_at);
CREATE INDEX ix_document_metadata_department ON public.document_metadata USING btree (department);
CREATE INDEX ix_document_metadata_document_type ON public.document_metadata USING btree (document_type);
CREATE INDEX ix_document_metadata_embedding_status ON public.document_metadata USING btree (embedding_status);
CREATE INDEX ix_document_metadata_id ON public.document_metadata USING btree (id);
CREATE INDEX ix_document_metadata_metadata_status ON public.document_metadata USING btree (metadata_status);
```

## `document_relations`

- **Rows:** `0` | **Columns:** `12` | **Indexes:** `8`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('document_relations_id_seq'::regclass)` | PK |
| `source_doc_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `target_doc_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `relation_type` | `VARCHAR(40)` | NO | — | — |
| `effective_from` | `DATE` | YES | — | — |
| `effective_to` | `DATE` | YES | — | — |
| `confidence` | `DOUBLE PRECISION` | YES | — | — |
| `status` | `VARCHAR(30)` | NO | — | — |
| `notes` | `TEXT` | YES | — | — |
| `verified_by` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `verified_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."document_relations" (
    "id" INTEGER NOT NULL DEFAULT nextval('document_relations_id_seq'::regclass),
    "source_doc_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "target_doc_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "relation_type" VARCHAR(40) NOT NULL,
    "effective_from" DATE,
    "effective_to" DATE,
    "confidence" DOUBLE PRECISION,
    "status" VARCHAR(30) NOT NULL,
    "notes" TEXT,
    "verified_by" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "verified_at" TIMESTAMP WITHOUT TIME ZONE,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_doc_rel_target_status ON public.document_relations USING btree (target_doc_id, status);
CREATE INDEX ix_document_relations_id ON public.document_relations USING btree (id);
CREATE INDEX ix_document_relations_relation_type ON public.document_relations USING btree (relation_type);
CREATE INDEX ix_document_relations_source_doc_id ON public.document_relations USING btree (source_doc_id);
CREATE INDEX ix_document_relations_status ON public.document_relations USING btree (status);
CREATE INDEX ix_document_relations_target_doc_id ON public.document_relations USING btree (target_doc_id);
CREATE UNIQUE INDEX uq_doc_relation_edge ON public.document_relations USING btree (source_doc_id, target_doc_id, relation_type);
```

## `documents`

- **Rows:** `355` | **Columns:** `45` | **Indexes:** `30`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('documents_id_seq'::regclass)` | PK |
| `filename` | `CHARACTER VARYING` | YES | — | — |
| `file_type` | `CHARACTER VARYING` | YES | — | — |
| `file_path` | `CHARACTER VARYING` | YES | — | — |
| `s3_url` | `CHARACTER VARYING` | YES | — | — |
| `extracted_text` | `TEXT` | YES | — | — |
| `uploaded_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |
| `visibility_level` | `VARCHAR(50)` | YES | `'public'::character varying` | — |
| `institution_id` | `INTEGER` | YES | — | FK → `institutions(id) ON DELETE SET NULL` |
| `uploader_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `approval_status` | `VARCHAR(50)` | YES | `'pending'::character varying` | — |
| `approved_by` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `approved_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `additional_metadata` | `TEXT` | YES | — | — |
| `download_allowed` | `BOOLEAN` | NO | `false` | — |
| `version` | `VARCHAR(50)` | YES | `'1.0'::character varying` | — |
| `user_description` | `TEXT` | YES | — | — |
| `requires_moe_approval` | `BOOLEAN` | NO | `false` | — |
| `escalated_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `rejection_reason` | `TEXT` | YES | — | — |
| `expiry_date` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `is_scanned` | `BOOLEAN` | YES | `false` | — |
| `ocr_status` | `VARCHAR(20)` | YES | — | — |
| `ocr_confidence` | `DOUBLE PRECISION` | YES | — | — |
| `scraped_from_url` | `VARCHAR(500)` | YES | — | — |
| `file_hash` | `VARCHAR(64)` | YES | — | — |
| `document_family_id` | `INTEGER` | YES | — | FK → `document_families(id) ON DELETE SET NULL` |
| `version_number` | `NUMERIC` | NO | `1.0` | — |
| `version_date` | `DATE` | YES | — | — |
| `is_latest_version` | `BOOLEAN` | NO | `true` | — |
| `family_id` | `INTEGER` | YES | — | FK → `document_families(id)` |
| `superseded_by_id` | `INTEGER` | YES | — | FK → `documents(id)` |
| `supersedes_id` | `INTEGER` | YES | — | FK → `documents(id)` |
| `content_hash` | `VARCHAR(64)` | YES | — | — |
| `source_url` | `VARCHAR(1000)` | YES | — | — |
| `last_modified_at_source` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `major_version` | `INTEGER` | YES | `1` | — |
| `minor_version` | `INTEGER` | YES | `0` | — |
| `issued_date` | `DATE` | YES | — | — |
| `effective_from` | `DATE` | YES | — | — |
| `effective_to` | `DATE` | YES | — | — |
| `circular_number` | `VARCHAR(120)` | YES | — | — |
| `doc_nature` | `VARCHAR(40)` | YES | `'PRINCIPAL'::character varying` | — |
| `binary_sha256` | `VARCHAR(64)` | YES | — | — |
| `simhash` | `BIGINT` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."documents" (
    "id" INTEGER NOT NULL DEFAULT nextval('documents_id_seq'::regclass),
    "filename" CHARACTER VARYING,
    "file_type" CHARACTER VARYING,
    "file_path" CHARACTER VARYING,
    "s3_url" CHARACTER VARYING,
    "extracted_text" TEXT,
    "uploaded_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    "visibility_level" VARCHAR(50) DEFAULT 'public'::character varying,
    "institution_id" INTEGER REFERENCES institutions(id) ON DELETE SET NULL,
    "uploader_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "approval_status" VARCHAR(50) DEFAULT 'pending'::character varying,
    "approved_by" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "approved_at" TIMESTAMP WITHOUT TIME ZONE,
    "additional_metadata" TEXT,
    "download_allowed" BOOLEAN NOT NULL DEFAULT false,
    "version" VARCHAR(50) DEFAULT '1.0'::character varying,
    "user_description" TEXT,
    "requires_moe_approval" BOOLEAN NOT NULL DEFAULT false,
    "escalated_at" TIMESTAMP WITHOUT TIME ZONE,
    "rejection_reason" TEXT,
    "expiry_date" TIMESTAMP WITHOUT TIME ZONE,
    "is_scanned" BOOLEAN DEFAULT false,
    "ocr_status" VARCHAR(20),
    "ocr_confidence" DOUBLE PRECISION,
    "scraped_from_url" VARCHAR(500),
    "file_hash" VARCHAR(64),
    "document_family_id" INTEGER REFERENCES document_families(id) ON DELETE SET NULL,
    "version_number" NUMERIC NOT NULL DEFAULT 1.0,
    "version_date" DATE,
    "is_latest_version" BOOLEAN NOT NULL DEFAULT true,
    "family_id" INTEGER REFERENCES document_families(id),
    "superseded_by_id" INTEGER REFERENCES documents(id),
    "supersedes_id" INTEGER REFERENCES documents(id),
    "content_hash" VARCHAR(64),
    "source_url" VARCHAR(1000),
    "last_modified_at_source" TIMESTAMP WITHOUT TIME ZONE,
    "major_version" INTEGER DEFAULT 1,
    "minor_version" INTEGER DEFAULT 0,
    "issued_date" DATE,
    "effective_from" DATE,
    "effective_to" DATE,
    "circular_number" VARCHAR(120),
    "doc_nature" VARCHAR(40) DEFAULT 'PRINCIPAL'::character varying,
    "binary_sha256" VARCHAR(64),
    "simhash" BIGINT,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_doc_approval_status ON public.documents USING btree (approval_status);
CREATE INDEX idx_doc_family ON public.documents USING btree (document_family_id);
CREATE INDEX idx_doc_family_version_date ON public.documents USING btree (document_family_id, version_date DESC) WHERE (document_family_id IS NOT NULL);
CREATE INDEX idx_doc_file_hash ON public.documents USING btree (file_hash);
CREATE INDEX idx_doc_institution ON public.documents USING btree (institution_id);
CREATE INDEX idx_doc_is_latest ON public.documents USING btree (is_latest_version);
CREATE INDEX idx_doc_latest_approved ON public.documents USING btree (is_latest_version, approval_status) WHERE ((is_latest_version = true) AND ((approval_status)::text = 'approved'::text));
CREATE INDEX idx_doc_latest_family ON public.documents USING btree (document_family_id, is_latest_version) WHERE (is_latest_version = true);
CREATE INDEX idx_doc_requires_moe ON public.documents USING btree (requires_moe_approval);
CREATE INDEX idx_doc_uploaded_at ON public.documents USING btree (uploaded_at);
CREATE INDEX idx_doc_uploader ON public.documents USING btree (uploader_id);
CREATE INDEX idx_doc_version_date ON public.documents USING btree (version_date);
CREATE INDEX idx_doc_version_date_desc ON public.documents USING btree (version_date DESC);
CREATE INDEX idx_doc_visibility_institution ON public.documents USING btree (visibility_level, institution_id);
CREATE INDEX idx_documents_binary_sha256 ON public.documents USING btree (binary_sha256);
CREATE INDEX idx_documents_circular_number ON public.documents USING btree (circular_number);
CREATE INDEX idx_documents_content_hash ON public.documents USING btree (content_hash);
CREATE INDEX idx_documents_doc_nature ON public.documents USING btree (doc_nature);
CREATE INDEX idx_documents_effective_from ON public.documents USING btree (effective_from);
CREATE INDEX idx_documents_family_id ON public.documents USING btree (family_id);
CREATE INDEX idx_documents_family_latest ON public.documents USING btree (family_id, is_latest_version);
CREATE INDEX idx_documents_ocr_status ON public.documents USING btree (ocr_status);
CREATE INDEX idx_documents_source_url ON public.documents USING btree (source_url);
CREATE INDEX idx_requires_moe_approval ON public.documents USING btree (requires_moe_approval);
CREATE INDEX ix_documents_approval_status ON public.documents USING btree (approval_status);
CREATE INDEX ix_documents_filename ON public.documents USING btree (filename);
CREATE INDEX ix_documents_id ON public.documents USING btree (id);
CREATE UNIQUE INDEX uq_documents_binary_sha256 ON public.documents USING btree (binary_sha256) WHERE (binary_sha256 IS NOT NULL);
CREATE UNIQUE INDEX uq_documents_family_single_latest ON public.documents USING btree (document_family_id) WHERE ((document_family_id IS NOT NULL) AND (is_latest_version = true));
```

## `external_data_sources`

- **Rows:** `0` | **Columns:** `36` | **Indexes:** `8`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('external_data_sources_id_seq'::regclass)` | PK |
| `name` | `VARCHAR(200)` | NO | — | — |
| `ministry_name` | `VARCHAR(200)` | NO | — | — |
| `description` | `TEXT` | YES | — | — |
| `db_type` | `VARCHAR(50)` | NO | — | — |
| `host` | `VARCHAR(255)` | NO | — | — |
| `port` | `INTEGER` | NO | — | — |
| `database_name` | `VARCHAR(100)` | NO | — | — |
| `username` | `VARCHAR(100)` | NO | — | — |
| `password_encrypted` | `TEXT` | YES | — | — |
| `table_name` | `VARCHAR(100)` | YES | — | — |
| `file_column` | `VARCHAR(100)` | YES | — | — |
| `filename_column` | `VARCHAR(100)` | YES | — | — |
| `metadata_columns` | `JSON` | YES | — | — |
| `sync_enabled` | `BOOLEAN` | NO | `true` | — |
| `sync_frequency` | `VARCHAR(20)` | NO | — | — |
| `last_sync_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `last_sync_status` | `VARCHAR(20)` | YES | — | — |
| `last_sync_message` | `TEXT` | YES | — | — |
| `total_documents_synced` | `INTEGER` | NO | `0` | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `storage_type` | `VARCHAR(20)` | YES | — | — |
| `supabase_url` | `VARCHAR(500)` | YES | — | — |
| `supabase_key_encrypted` | `TEXT` | YES | — | — |
| `supabase_bucket` | `VARCHAR(100)` | YES | — | — |
| `file_path_prefix` | `VARCHAR(200)` | YES | — | — |
| `institution_id` | `INTEGER` | YES | — | FK → `institutions(id) ON DELETE SET NULL` |
| `requested_by_user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `approved_by_user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `request_status` | `VARCHAR(20)` | NO | `'approved'::character varying` | — |
| `data_classification` | `VARCHAR(20)` | YES | — | — |
| `request_notes` | `TEXT` | YES | — | — |
| `rejection_reason` | `TEXT` | YES | — | — |
| `requested_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |
| `approved_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."external_data_sources" (
    "id" INTEGER NOT NULL DEFAULT nextval('external_data_sources_id_seq'::regclass),
    "name" VARCHAR(200) NOT NULL,
    "ministry_name" VARCHAR(200) NOT NULL,
    "description" TEXT,
    "db_type" VARCHAR(50) NOT NULL,
    "host" VARCHAR(255) NOT NULL,
    "port" INTEGER NOT NULL,
    "database_name" VARCHAR(100) NOT NULL,
    "username" VARCHAR(100) NOT NULL,
    "password_encrypted" TEXT,
    "table_name" VARCHAR(100),
    "file_column" VARCHAR(100),
    "filename_column" VARCHAR(100),
    "metadata_columns" JSON,
    "sync_enabled" BOOLEAN NOT NULL DEFAULT true,
    "sync_frequency" VARCHAR(20) NOT NULL,
    "last_sync_at" TIMESTAMP WITHOUT TIME ZONE,
    "last_sync_status" VARCHAR(20),
    "last_sync_message" TEXT,
    "total_documents_synced" INTEGER NOT NULL DEFAULT 0,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "storage_type" VARCHAR(20),
    "supabase_url" VARCHAR(500),
    "supabase_key_encrypted" TEXT,
    "supabase_bucket" VARCHAR(100),
    "file_path_prefix" VARCHAR(200),
    "institution_id" INTEGER REFERENCES institutions(id) ON DELETE SET NULL,
    "requested_by_user_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "approved_by_user_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "request_status" VARCHAR(20) NOT NULL DEFAULT 'approved'::character varying,
    "data_classification" VARCHAR(20),
    "request_notes" TEXT,
    "rejection_reason" TEXT,
    "requested_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    "approved_at" TIMESTAMP WITHOUT TIME ZONE,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_external_data_sources_classification ON public.external_data_sources USING btree (data_classification);
CREATE INDEX idx_external_data_sources_institution ON public.external_data_sources USING btree (institution_id);
CREATE INDEX idx_external_data_sources_requester ON public.external_data_sources USING btree (requested_by_user_id);
CREATE INDEX idx_external_data_sources_status ON public.external_data_sources USING btree (request_status);
CREATE INDEX ix_external_data_sources_id ON public.external_data_sources USING btree (id);
CREATE INDEX ix_external_data_sources_ministry_name ON public.external_data_sources USING btree (ministry_name);
CREATE UNIQUE INDEX ix_external_data_sources_name ON public.external_data_sources USING btree (name);
```

## `institutions`

- **Rows:** `6` | **Columns:** `8` | **Indexes:** `5`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('institutions_id_seq'::regclass)` | PK |
| `name` | `VARCHAR(255)` | NO | — | — |
| `location` | `VARCHAR(255)` | YES | — | — |
| `type` | `VARCHAR(50)` | NO | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |
| `parent_ministry_id` | `INTEGER` | YES | — | — |
| `deleted_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `deleted_by` | `INTEGER` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."institutions" (
    "id" INTEGER NOT NULL DEFAULT nextval('institutions_id_seq'::regclass),
    "name" VARCHAR(255) NOT NULL,
    "location" VARCHAR(255),
    "type" VARCHAR(50) NOT NULL,
    "created_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    "parent_ministry_id" INTEGER,
    "deleted_at" TIMESTAMP WITHOUT TIME ZONE,
    "deleted_by" INTEGER,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_institutions_deleted_at ON public.institutions USING btree (deleted_at);
CREATE INDEX idx_institutions_parent_ministry ON public.institutions USING btree (parent_ministry_id);
CREATE UNIQUE INDEX institutions_name_key ON public.institutions USING btree (name);
CREATE INDEX ix_institutions_id ON public.institutions USING btree (id);
```

## `notifications`

- **Rows:** `0` | **Columns:** `13` | **Indexes:** `6`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('notifications_id_seq'::regclass)` | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users(id) ON DELETE CASCADE` |
| `title` | `VARCHAR(255)` | NO | — | — |
| `message` | `TEXT` | NO | — | — |
| `type` | `VARCHAR(50)` | NO | — | — |
| `priority` | `VARCHAR(20)` | NO | — | — |
| `read` | `BOOLEAN` | NO | `false` | — |
| `read_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `action_url` | `VARCHAR(500)` | YES | — | — |
| `action_label` | `VARCHAR(100)` | YES | — | — |
| `action_metadata` | `JSONB` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |
| `expires_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."notifications" (
    "id" INTEGER NOT NULL DEFAULT nextval('notifications_id_seq'::regclass),
    "user_id" INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    "title" VARCHAR(255) NOT NULL,
    "message" TEXT NOT NULL,
    "type" VARCHAR(50) NOT NULL,
    "priority" VARCHAR(20) NOT NULL,
    "read" BOOLEAN NOT NULL DEFAULT false,
    "read_at" TIMESTAMP WITHOUT TIME ZONE,
    "action_url" VARCHAR(500),
    "action_label" VARCHAR(100),
    "action_metadata" JSONB,
    "created_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    "expires_at" TIMESTAMP WITHOUT TIME ZONE,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_notifications_user_read ON public.notifications USING btree (user_id, read);
CREATE INDEX ix_notifications_created_at ON public.notifications USING btree (created_at);
CREATE INDEX ix_notifications_priority ON public.notifications USING btree (priority);
CREATE INDEX ix_notifications_type ON public.notifications USING btree (type);
CREATE INDEX ix_notifications_user_id ON public.notifications USING btree (user_id);
```

## `ocr_results`

- **Rows:** `0` | **Columns:** `19` | **Indexes:** `8`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('ocr_results_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `engine_used` | `VARCHAR(50)` | NO | — | — |
| `confidence_score` | `DOUBLE PRECISION` | YES | — | — |
| `extraction_time` | `DOUBLE PRECISION` | YES | — | — |
| `language_detected` | `VARCHAR(50)` | YES | — | — |
| `preprocessing_applied` | `JSONB` | YES | — | — |
| `raw_result` | `TEXT` | YES | — | — |
| `processed_result` | `TEXT` | YES | — | — |
| `needs_review` | `BOOLEAN` | NO | — | — |
| `quality_score` | `DOUBLE PRECISION` | YES | — | — |
| `issues` | `JSONB` | YES | — | — |
| `pages_with_ocr` | `JSONB` | YES | — | — |
| `pages_with_text` | `JSONB` | YES | — | — |
| `rotation_corrected` | `INTEGER` | YES | — | — |
| `tables_extracted` | `JSONB` | YES | — | — |
| `reviewed_by` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `reviewed_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."ocr_results" (
    "id" INTEGER NOT NULL DEFAULT nextval('ocr_results_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "engine_used" VARCHAR(50) NOT NULL,
    "confidence_score" DOUBLE PRECISION,
    "extraction_time" DOUBLE PRECISION,
    "language_detected" VARCHAR(50),
    "preprocessing_applied" JSONB,
    "raw_result" TEXT,
    "processed_result" TEXT,
    "needs_review" BOOLEAN NOT NULL,
    "quality_score" DOUBLE PRECISION,
    "issues" JSONB,
    "pages_with_ocr" JSONB,
    "pages_with_text" JSONB,
    "rotation_corrected" INTEGER,
    "tables_extracted" JSONB,
    "reviewed_by" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "reviewed_at" TIMESTAMP WITHOUT TIME ZONE,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_ocr_confidence ON public.ocr_results USING btree (confidence_score);
CREATE INDEX idx_ocr_document_id ON public.ocr_results USING btree (document_id);
CREATE INDEX idx_ocr_needs_review ON public.ocr_results USING btree (needs_review);
CREATE INDEX ix_ocr_results_confidence_score ON public.ocr_results USING btree (confidence_score);
CREATE INDEX ix_ocr_results_document_id ON public.ocr_results USING btree (document_id);
CREATE INDEX ix_ocr_results_id ON public.ocr_results USING btree (id);
CREATE INDEX ix_ocr_results_needs_review ON public.ocr_results USING btree (needs_review);
```

## `review_queue`

- **Rows:** `0` | **Columns:** `11` | **Indexes:** `7`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('review_queue_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `reason` | `VARCHAR(100)` | NO | — | — |
| `confidence_score` | `DOUBLE PRECISION` | YES | — | — |
| `priority` | `INTEGER` | NO | `5` | — |
| `status` | `VARCHAR(20)` | NO | `'pending'::character varying` | — |
| `review_notes` | `TEXT` | YES | — | — |
| `reviewed_by_user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `reviewed_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."review_queue" (
    "id" INTEGER NOT NULL DEFAULT nextval('review_queue_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "reason" VARCHAR(100) NOT NULL,
    "confidence_score" DOUBLE PRECISION,
    "priority" INTEGER NOT NULL DEFAULT 5,
    "status" VARCHAR(20) NOT NULL DEFAULT 'pending'::character varying,
    "review_notes" TEXT,
    "reviewed_by_user_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "reviewed_at" TIMESTAMP WITHOUT TIME ZONE,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_review_queue_created ON public.review_queue USING btree (created_at);
CREATE INDEX idx_review_queue_priority ON public.review_queue USING btree (priority);
CREATE INDEX idx_review_queue_reason ON public.review_queue USING btree (reason);
CREATE INDEX idx_review_queue_status ON public.review_queue USING btree (status);
CREATE INDEX idx_review_queue_status_priority ON public.review_queue USING btree (status, priority DESC) WHERE ((status)::text = 'pending'::text);
CREATE INDEX ix_review_queue_document_id ON public.review_queue USING btree (document_id);
```

## `scraped_document_tracker`

- **Rows:** `109` | **Columns:** `10` | **Indexes:** `8`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('scraped_document_tracker_id_seq'::regclass)` | PK |
| `document_url` | `VARCHAR(1000)` | NO | — | — |
| `content_hash` | `VARCHAR(64)` | NO | — | — |
| `first_scraped_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `last_seen_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `source_id` | `INTEGER` | YES | — | FK → `web_scraping_sources(id) ON DELETE SET NULL` |
| `document_id` | `INTEGER` | YES | — | FK → `documents(id) ON DELETE SET NULL` |
| `scrape_count` | `INTEGER` | NO | `1` | — |
| `status` | `VARCHAR(20)` | NO | `'tracked'::character varying` | — |
| `scrape_metadata` | `JSONB` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."scraped_document_tracker" (
    "id" INTEGER NOT NULL DEFAULT nextval('scraped_document_tracker_id_seq'::regclass),
    "document_url" VARCHAR(1000) NOT NULL,
    "content_hash" VARCHAR(64) NOT NULL,
    "first_scraped_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "last_seen_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "source_id" INTEGER REFERENCES web_scraping_sources(id) ON DELETE SET NULL,
    "document_id" INTEGER REFERENCES documents(id) ON DELETE SET NULL,
    "scrape_count" INTEGER NOT NULL DEFAULT 1,
    "status" VARCHAR(20) NOT NULL DEFAULT 'tracked'::character varying,
    "scrape_metadata" JSONB,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_tracker_hash ON public.scraped_document_tracker USING btree (content_hash);
CREATE INDEX idx_tracker_source ON public.scraped_document_tracker USING btree (source_id);
CREATE INDEX ix_scraped_document_tracker_content_hash ON public.scraped_document_tracker USING btree (content_hash);
CREATE INDEX ix_scraped_document_tracker_document_id ON public.scraped_document_tracker USING btree (document_id);
CREATE UNIQUE INDEX ix_scraped_document_tracker_document_url ON public.scraped_document_tracker USING btree (document_url);
CREATE INDEX ix_scraped_document_tracker_id ON public.scraped_document_tracker USING btree (id);
CREATE INDEX ix_scraped_document_tracker_source_id ON public.scraped_document_tracker USING btree (source_id);
```

## `scraped_documents`

- **Rows:** `0` | **Columns:** `11` | **Indexes:** `10`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('scraped_documents_id_seq'::regclass)` | PK |
| `document_id` | `INTEGER` | NO | — | FK → `documents(id) ON DELETE CASCADE` |
| `source_id` | `INTEGER` | YES | — | FK → `web_scraping_sources(id) ON DELETE SET NULL` |
| `source_url` | `VARCHAR(500)` | NO | — | — |
| `source_page` | `VARCHAR(500)` | YES | — | — |
| `source_domain` | `VARCHAR(200)` | NO | — | — |
| `credibility_score` | `INTEGER` | NO | `50` | — |
| `scraped_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `file_hash` | `VARCHAR(64)` | YES | — | — |
| `provenance_metadata` | `JSONB` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."scraped_documents" (
    "id" INTEGER NOT NULL DEFAULT nextval('scraped_documents_id_seq'::regclass),
    "document_id" INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    "source_id" INTEGER REFERENCES web_scraping_sources(id) ON DELETE SET NULL,
    "source_url" VARCHAR(500) NOT NULL,
    "source_page" VARCHAR(500),
    "source_domain" VARCHAR(200) NOT NULL,
    "credibility_score" INTEGER NOT NULL DEFAULT 50,
    "scraped_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "file_hash" VARCHAR(64),
    "provenance_metadata" JSONB,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_scraped_docs_domain ON public.scraped_documents USING btree (source_domain);
CREATE INDEX idx_scraped_docs_hash ON public.scraped_documents USING btree (file_hash);
CREATE INDEX idx_scraped_docs_source ON public.scraped_documents USING btree (source_id);
CREATE UNIQUE INDEX ix_scraped_documents_document_id ON public.scraped_documents USING btree (document_id);
CREATE INDEX ix_scraped_documents_file_hash ON public.scraped_documents USING btree (file_hash);
CREATE INDEX ix_scraped_documents_id ON public.scraped_documents USING btree (id);
CREATE INDEX ix_scraped_documents_scraped_at ON public.scraped_documents USING btree (scraped_at);
CREATE INDEX ix_scraped_documents_source_domain ON public.scraped_documents USING btree (source_domain);
CREATE INDEX ix_scraped_documents_source_id ON public.scraped_documents USING btree (source_id);
```

## `scraper_logs`

- **Rows:** `48` | **Columns:** `12` | **Indexes:** `7`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('scraper_logs_id_seq'::regclass)` | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users(id) ON DELETE CASCADE` |
| `query` | `VARCHAR(500)` | NO | — | — |
| `source` | `VARCHAR(50)` | NO | — | — |
| `pdfs_found` | `INTEGER` | YES | `0` | — |
| `pdfs_processed` | `INTEGER` | YES | `0` | — |
| `from_cache` | `BOOLEAN` | YES | `false` | — |
| `processing_time` | `DOUBLE PRECISION` | YES | — | — |
| `status` | `VARCHAR(50)` | NO | — | — |
| `error_message` | `TEXT` | YES | — | — |
| `scraper_metadata` | `JSONB` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."scraper_logs" (
    "id" INTEGER NOT NULL DEFAULT nextval('scraper_logs_id_seq'::regclass),
    "user_id" INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    "query" VARCHAR(500) NOT NULL,
    "source" VARCHAR(50) NOT NULL,
    "pdfs_found" INTEGER DEFAULT 0,
    "pdfs_processed" INTEGER DEFAULT 0,
    "from_cache" BOOLEAN DEFAULT false,
    "processing_time" DOUBLE PRECISION,
    "status" VARCHAR(50) NOT NULL,
    "error_message" TEXT,
    "scraper_metadata" JSONB,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX ix_scraper_logs_created_at ON public.scraper_logs USING btree (created_at);
CREATE INDEX ix_scraper_logs_from_cache ON public.scraper_logs USING btree (from_cache);
CREATE INDEX ix_scraper_logs_query ON public.scraper_logs USING btree (query);
CREATE INDEX ix_scraper_logs_source ON public.scraper_logs USING btree (source);
CREATE INDEX ix_scraper_logs_status ON public.scraper_logs USING btree (status);
CREATE INDEX ix_scraper_logs_user_id ON public.scraper_logs USING btree (user_id);
```

## `scraping_jobs`

- **Rows:** `62` | **Columns:** `30` | **Indexes:** `7`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('scraping_jobs_id_seq'::regclass)` | PK |
| `source_id` | `INTEGER` | YES | — | FK → `web_scraping_sources(id) ON DELETE CASCADE` |
| `status` | `VARCHAR(20)` | NO | — | — |
| `started_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `completed_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `documents_discovered` | `INTEGER` | YES | — | — |
| `documents_matched` | `INTEGER` | YES | — | — |
| `documents_new` | `INTEGER` | YES | — | — |
| `documents_skipped` | `INTEGER` | YES | — | — |
| `error_message` | `TEXT` | YES | — | — |
| `retry_count` | `INTEGER` | NO | `0` | — |
| `triggered_by` | `VARCHAR(20)` | YES | `'manual'::character varying` | — |
| `execution_time_seconds` | `INTEGER` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | — | — |
| `job_type` | `VARCHAR(50)` | NO | `'bulk'::character varying` | — |
| `max_documents_per_source` | `INTEGER` | YES | — | — |
| `documents_downloaded` | `INTEGER` | NO | `0` | — |
| `documents_processed` | `INTEGER` | NO | `0` | — |
| `documents_added` | `INTEGER` | NO | `0` | — |
| `duplicates_skipped` | `INTEGER` | NO | `0` | — |
| `errors_count` | `INTEGER` | NO | `0` | — |
| `error_details` | `JSONB` | YES | — | — |
| `job_metadata` | `JSONB` | YES | — | — |
| `source_ids` | `int4[]` | YES | — | — |
| `sources_total` | `INTEGER` | YES | `0` | — |
| `sources_completed` | `INTEGER` | YES | `0` | — |
| `sources_failed` | `INTEGER` | YES | `0` | — |
| `documents_found` | `INTEGER` | YES | `0` | — |
| `created_by_user_id` | `INTEGER` | YES | — | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."scraping_jobs" (
    "id" INTEGER NOT NULL DEFAULT nextval('scraping_jobs_id_seq'::regclass),
    "source_id" INTEGER REFERENCES web_scraping_sources(id) ON DELETE CASCADE,
    "status" VARCHAR(20) NOT NULL,
    "started_at" TIMESTAMP WITHOUT TIME ZONE,
    "completed_at" TIMESTAMP WITHOUT TIME ZONE,
    "documents_discovered" INTEGER,
    "documents_matched" INTEGER,
    "documents_new" INTEGER,
    "documents_skipped" INTEGER,
    "error_message" TEXT,
    "retry_count" INTEGER NOT NULL DEFAULT 0,
    "triggered_by" VARCHAR(20) DEFAULT 'manual'::character varying,
    "execution_time_seconds" INTEGER,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    "job_type" VARCHAR(50) NOT NULL DEFAULT 'bulk'::character varying,
    "max_documents_per_source" INTEGER,
    "documents_downloaded" INTEGER NOT NULL DEFAULT 0,
    "documents_processed" INTEGER NOT NULL DEFAULT 0,
    "documents_added" INTEGER NOT NULL DEFAULT 0,
    "duplicates_skipped" INTEGER NOT NULL DEFAULT 0,
    "errors_count" INTEGER NOT NULL DEFAULT 0,
    "error_details" JSONB,
    "job_metadata" JSONB,
    "source_ids" int4[],
    "sources_total" INTEGER DEFAULT 0,
    "sources_completed" INTEGER DEFAULT 0,
    "sources_failed" INTEGER DEFAULT 0,
    "documents_found" INTEGER DEFAULT 0,
    "created_by_user_id" INTEGER,
    "updated_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_scraping_jobs_created ON public.scraping_jobs USING btree (created_at);
CREATE INDEX idx_scraping_jobs_source_status ON public.scraping_jobs USING btree (source_id, status);
CREATE INDEX ix_scraping_jobs_created_at ON public.scraping_jobs USING btree (created_at);
CREATE INDEX ix_scraping_jobs_id ON public.scraping_jobs USING btree (id);
CREATE INDEX ix_scraping_jobs_source_id ON public.scraping_jobs USING btree (source_id);
CREATE INDEX ix_scraping_jobs_status ON public.scraping_jobs USING btree (status);
```

## `source_health_metrics`

- **Rows:** `3` | **Columns:** `13` | **Indexes:** `6`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('source_health_metrics_id_seq'::regclass)` | PK |
| `source_id` | `INTEGER` | NO | — | FK → `web_scraping_sources(id) ON DELETE CASCADE` |
| `total_executions` | `INTEGER` | NO | `0` | — |
| `successful_executions` | `INTEGER` | NO | `0` | — |
| `failed_executions` | `INTEGER` | NO | `0` | — |
| `consecutive_failures` | `INTEGER` | NO | `0` | — |
| `last_success_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `last_failure_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `average_execution_time` | `DOUBLE PRECISION` | YES | `0.0` | — |
| `total_documents_found` | `INTEGER` | NO | `0` | — |
| `average_documents_per_run` | `DOUBLE PRECISION` | YES | `0.0` | — |
| `last_updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `health_score` | `DOUBLE PRECISION` | NO | `100.0` | — |

```sql
CREATE TABLE IF NOT EXISTS public."source_health_metrics" (
    "id" INTEGER NOT NULL DEFAULT nextval('source_health_metrics_id_seq'::regclass),
    "source_id" INTEGER NOT NULL REFERENCES web_scraping_sources(id) ON DELETE CASCADE,
    "total_executions" INTEGER NOT NULL DEFAULT 0,
    "successful_executions" INTEGER NOT NULL DEFAULT 0,
    "failed_executions" INTEGER NOT NULL DEFAULT 0,
    "consecutive_failures" INTEGER NOT NULL DEFAULT 0,
    "last_success_at" TIMESTAMP WITHOUT TIME ZONE,
    "last_failure_at" TIMESTAMP WITHOUT TIME ZONE,
    "average_execution_time" DOUBLE PRECISION DEFAULT 0.0,
    "total_documents_found" INTEGER NOT NULL DEFAULT 0,
    "average_documents_per_run" DOUBLE PRECISION DEFAULT 0.0,
    "last_updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "health_score" DOUBLE PRECISION NOT NULL DEFAULT 100.0,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_health_metrics_failures ON public.source_health_metrics USING btree (consecutive_failures);
CREATE INDEX idx_health_metrics_source ON public.source_health_metrics USING btree (source_id);
CREATE INDEX idx_health_score ON public.source_health_metrics USING btree (health_score);
CREATE INDEX ix_source_health_metrics_id ON public.source_health_metrics USING btree (id);
CREATE UNIQUE INDEX ix_source_health_metrics_source_id ON public.source_health_metrics USING btree (source_id);
```

## `sync_logs`

- **Rows:** `0` | **Columns:** `11` | **Indexes:** `3`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('sync_logs_id_seq'::regclass)` | PK |
| `source_id` | `INTEGER` | NO | — | — |
| `source_name` | `VARCHAR(200)` | NO | — | — |
| `status` | `VARCHAR(20)` | NO | — | — |
| `documents_fetched` | `INTEGER` | NO | — | — |
| `documents_processed` | `INTEGER` | NO | — | — |
| `documents_failed` | `INTEGER` | NO | — | — |
| `error_message` | `TEXT` | YES | — | — |
| `sync_duration_seconds` | `INTEGER` | YES | — | — |
| `started_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | — | — |
| `completed_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."sync_logs" (
    "id" INTEGER NOT NULL DEFAULT nextval('sync_logs_id_seq'::regclass),
    "source_id" INTEGER NOT NULL,
    "source_name" VARCHAR(200) NOT NULL,
    "status" VARCHAR(20) NOT NULL,
    "documents_fetched" INTEGER NOT NULL,
    "documents_processed" INTEGER NOT NULL,
    "documents_failed" INTEGER NOT NULL,
    "error_message" TEXT,
    "sync_duration_seconds" INTEGER,
    "started_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    "completed_at" TIMESTAMP WITHOUT TIME ZONE,
    PRIMARY KEY ("id")
);
CREATE INDEX ix_sync_logs_id ON public.sync_logs USING btree (id);
CREATE INDEX ix_sync_logs_source_id ON public.sync_logs USING btree (source_id);
```

## `user_notes`

- **Rows:** `4` | **Columns:** `10` | **Indexes:** `7`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('user_notes_id_seq'::regclass)` | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users(id) ON DELETE CASCADE` |
| `document_id` | `INTEGER` | YES | — | FK → `documents(id) ON DELETE CASCADE` |
| `title` | `VARCHAR(500)` | YES | — | — |
| `content` | `TEXT` | NO | — | — |
| `tags` | `varchar[]` | YES | — | — |
| `is_pinned` | `BOOLEAN` | NO | `false` | — |
| `color` | `VARCHAR(20)` | YES | — | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |

```sql
CREATE TABLE IF NOT EXISTS public."user_notes" (
    "id" INTEGER NOT NULL DEFAULT nextval('user_notes_id_seq'::regclass),
    "user_id" INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    "document_id" INTEGER REFERENCES documents(id) ON DELETE CASCADE,
    "title" VARCHAR(500),
    "content" TEXT NOT NULL,
    "tags" varchar[],
    "is_pinned" BOOLEAN NOT NULL DEFAULT false,
    "color" VARCHAR(20),
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    PRIMARY KEY ("id")
);
CREATE INDEX idx_user_notes_created ON public.user_notes USING btree (created_at);
CREATE INDEX idx_user_notes_user_document ON public.user_notes USING btree (user_id, document_id);
CREATE INDEX ix_user_notes_created_at ON public.user_notes USING btree (created_at);
CREATE INDEX ix_user_notes_document_id ON public.user_notes USING btree (document_id);
CREATE INDEX ix_user_notes_id ON public.user_notes USING btree (id);
CREATE INDEX ix_user_notes_user_id ON public.user_notes USING btree (user_id);
```

## `users`

- **Rows:** `4` | **Columns:** `12` | **Indexes:** `7`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('users_id_seq'::regclass)` | PK |
| `name` | `VARCHAR(255)` | NO | — | — |
| `email` | `VARCHAR(255)` | NO | — | — |
| `password_hash` | `VARCHAR(255)` | NO | — | — |
| `role` | `VARCHAR(50)` | NO | — | — |
| `institution_id` | `INTEGER` | YES | — | FK → `institutions(id) ON DELETE SET NULL` |
| `approved` | `BOOLEAN` | NO | `false` | — |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `now()` | — |
| `email_verified` | `BOOLEAN` | NO | `false` | — |
| `verification_token` | `VARCHAR(255)` | YES | — | — |
| `verification_token_expires` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."users" (
    "id" INTEGER NOT NULL DEFAULT nextval('users_id_seq'::regclass),
    "name" VARCHAR(255) NOT NULL,
    "email" VARCHAR(255) NOT NULL,
    "password_hash" VARCHAR(255) NOT NULL,
    "role" VARCHAR(50) NOT NULL,
    "institution_id" INTEGER REFERENCES institutions(id) ON DELETE SET NULL,
    "approved" BOOLEAN NOT NULL DEFAULT false,
    "created_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
    "email_verified" BOOLEAN NOT NULL DEFAULT false,
    "verification_token" VARCHAR(255),
    "verification_token_expires" TIMESTAMP WITHOUT TIME ZONE,
    PRIMARY KEY ("id")
);
CREATE INDEX ix_users_approved ON public.users USING btree (approved);
CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);
CREATE INDEX ix_users_email_verified ON public.users USING btree (email_verified);
CREATE INDEX ix_users_id ON public.users USING btree (id);
CREATE INDEX ix_users_role ON public.users USING btree (role);
CREATE UNIQUE INDEX ix_users_verification_token ON public.users USING btree (verification_token);
```

## `web_scraping_logs`

- **Rows:** `27` | **Columns:** `12` | **Indexes:** `6`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('web_scraping_logs_id_seq'::regclass)` | PK |
| `source_id` | `INTEGER` | NO | — | FK → `web_scraping_sources(id) ON DELETE CASCADE` |
| `source_name` | `VARCHAR(200)` | NO | — | — |
| `status` | `VARCHAR(20)` | NO | — | — |
| `documents_found` | `INTEGER` | NO | — | — |
| `documents_downloaded` | `INTEGER` | NO | — | — |
| `documents_processed` | `INTEGER` | NO | — | — |
| `documents_failed` | `INTEGER` | NO | — | — |
| `error_message` | `TEXT` | YES | — | — |
| `scrape_duration_seconds` | `INTEGER` | YES | — | — |
| `started_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | — | — |
| `completed_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."web_scraping_logs" (
    "id" INTEGER NOT NULL DEFAULT nextval('web_scraping_logs_id_seq'::regclass),
    "source_id" INTEGER NOT NULL REFERENCES web_scraping_sources(id) ON DELETE CASCADE,
    "source_name" VARCHAR(200) NOT NULL,
    "status" VARCHAR(20) NOT NULL,
    "documents_found" INTEGER NOT NULL,
    "documents_downloaded" INTEGER NOT NULL,
    "documents_processed" INTEGER NOT NULL,
    "documents_failed" INTEGER NOT NULL,
    "error_message" TEXT,
    "scrape_duration_seconds" INTEGER,
    "started_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    "completed_at" TIMESTAMP WITHOUT TIME ZONE,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_web_scrape_logs_source_date ON public.web_scraping_logs USING btree (source_id, started_at);
CREATE INDEX idx_web_scrape_logs_status ON public.web_scraping_logs USING btree (status);
CREATE INDEX ix_web_scraping_logs_id ON public.web_scraping_logs USING btree (id);
CREATE INDEX ix_web_scraping_logs_source_id ON public.web_scraping_logs USING btree (source_id);
CREATE INDEX ix_web_scraping_logs_started_at ON public.web_scraping_logs USING btree (started_at);
```

## `web_scraping_sources`

- **Rows:** `11` | **Columns:** `32` | **Indexes:** `8`

| Column | Type | Nullable | Default | Key / Reference |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `INTEGER` | NO | `nextval('web_scraping_sources_id_seq'::regclass)` | PK |
| `name` | `VARCHAR(200)` | NO | — | — |
| `url` | `VARCHAR(500)` | NO | — | — |
| `description` | `TEXT` | YES | — | — |
| `source_type` | `VARCHAR(50)` | NO | — | — |
| `credibility_score` | `INTEGER` | NO | `50` | — |
| `scraping_enabled` | `BOOLEAN` | NO | `true` | — |
| `scraping_frequency` | `VARCHAR(20)` | NO | — | — |
| `keywords` | `varchar[]` | YES | — | — |
| `max_documents_per_scrape` | `INTEGER` | YES | — | — |
| `document_section_selector` | `VARCHAR(200)` | YES | — | — |
| `last_scraped_at` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `last_scrape_status` | `VARCHAR(20)` | YES | — | — |
| `last_scrape_message` | `TEXT` | YES | — | — |
| `total_documents_scraped` | `INTEGER` | NO | `0` | — |
| `institution_id` | `INTEGER` | YES | — | FK → `institutions(id) ON DELETE SET NULL` |
| `created_by_user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `created_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `updated_at` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `now()` | — |
| `verified` | `BOOLEAN` | NO | `false` | — |
| `verification_date` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `verified_by_user_id` | `INTEGER` | YES | — | FK → `users(id) ON DELETE SET NULL` |
| `domain_pattern` | `VARCHAR(200)` | YES | — | — |
| `ssl_verified` | `BOOLEAN` | NO | `true` | — |
| `ssl_last_checked` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |
| `verification_notes` | `TEXT` | YES | — | — |
| `pagination_enabled` | `BOOLEAN` | NO | `false` | — |
| `max_pages` | `INTEGER` | NO | `10` | — |
| `schedule_type` | `VARCHAR(20)` | YES | — | — |
| `schedule_time` | `VARCHAR(10)` | YES | — | — |
| `schedule_enabled` | `BOOLEAN` | NO | `false` | — |
| `next_scheduled_run` | `TIMESTAMP WITHOUT TIME ZONE` | YES | — | — |

```sql
CREATE TABLE IF NOT EXISTS public."web_scraping_sources" (
    "id" INTEGER NOT NULL DEFAULT nextval('web_scraping_sources_id_seq'::regclass),
    "name" VARCHAR(200) NOT NULL,
    "url" VARCHAR(500) NOT NULL,
    "description" TEXT,
    "source_type" VARCHAR(50) NOT NULL,
    "credibility_score" INTEGER NOT NULL DEFAULT 50,
    "scraping_enabled" BOOLEAN NOT NULL DEFAULT true,
    "scraping_frequency" VARCHAR(20) NOT NULL,
    "keywords" varchar[],
    "max_documents_per_scrape" INTEGER,
    "document_section_selector" VARCHAR(200),
    "last_scraped_at" TIMESTAMP WITHOUT TIME ZONE,
    "last_scrape_status" VARCHAR(20),
    "last_scrape_message" TEXT,
    "total_documents_scraped" INTEGER NOT NULL DEFAULT 0,
    "institution_id" INTEGER REFERENCES institutions(id) ON DELETE SET NULL,
    "created_by_user_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "created_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "updated_at" TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    "verified" BOOLEAN NOT NULL DEFAULT false,
    "verification_date" TIMESTAMP WITHOUT TIME ZONE,
    "verified_by_user_id" INTEGER REFERENCES users(id) ON DELETE SET NULL,
    "domain_pattern" VARCHAR(200),
    "ssl_verified" BOOLEAN NOT NULL DEFAULT true,
    "ssl_last_checked" TIMESTAMP WITHOUT TIME ZONE,
    "verification_notes" TEXT,
    "pagination_enabled" BOOLEAN NOT NULL DEFAULT false,
    "max_pages" INTEGER NOT NULL DEFAULT 10,
    "schedule_type" VARCHAR(20),
    "schedule_time" VARCHAR(10),
    "schedule_enabled" BOOLEAN NOT NULL DEFAULT false,
    "next_scheduled_run" TIMESTAMP WITHOUT TIME ZONE,
    PRIMARY KEY ("id")
);
CREATE INDEX idx_web_sources_enabled ON public.web_scraping_sources USING btree (scraping_enabled);
CREATE INDEX idx_web_sources_institution ON public.web_scraping_sources USING btree (institution_id);
CREATE INDEX idx_web_sources_verified ON public.web_scraping_sources USING btree (verified);
CREATE INDEX ix_web_scraping_sources_created_by_user_id ON public.web_scraping_sources USING btree (created_by_user_id);
CREATE INDEX ix_web_scraping_sources_id ON public.web_scraping_sources USING btree (id);
CREATE INDEX ix_web_scraping_sources_institution_id ON public.web_scraping_sources USING btree (institution_id);
CREATE UNIQUE INDEX web_scraping_sources_name_key ON public.web_scraping_sources USING btree (name);
```
