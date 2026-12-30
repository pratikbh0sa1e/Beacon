"""Add bitemporal amendment tables, missing document columns, and SimHash LSH dedup indexes.

Revision ID: add_bitemporal_amendments_dedup
Revises: add_hybrid_hnsw_gin
Create Date: 2026-12-30
"""
from alembic import op


revision = "add_bitemporal_amendments_dedup"
down_revision = "add_hybrid_hnsw_gin"
branch_labels = None
depends_on = None


def upgrade():
    # 1. Add missing version_date + bitemporal / amendment / dedup columns on documents
    op.execute(
        """
        ALTER TABLE documents
            ADD COLUMN IF NOT EXISTS major_version INTEGER DEFAULT 1,
            ADD COLUMN IF NOT EXISTS minor_version INTEGER DEFAULT 0,
            ADD COLUMN IF NOT EXISTS version_date DATE,
            ADD COLUMN IF NOT EXISTS issued_date DATE,
            ADD COLUMN IF NOT EXISTS effective_from DATE,
            ADD COLUMN IF NOT EXISTS effective_to DATE,
            ADD COLUMN IF NOT EXISTS circular_number VARCHAR(120),
            ADD COLUMN IF NOT EXISTS doc_nature VARCHAR(40) DEFAULT 'PRINCIPAL',
            ADD COLUMN IF NOT EXISTS binary_sha256 VARCHAR(64),
            ADD COLUMN IF NOT EXISTS simhash BIGINT;
        """
    )

    op.execute("CREATE INDEX IF NOT EXISTS idx_documents_effective_from ON documents (effective_from);")
    op.execute("CREATE INDEX IF NOT EXISTS idx_documents_circular_number ON documents (circular_number);")
    op.execute("CREATE INDEX IF NOT EXISTS idx_documents_doc_nature ON documents (doc_nature);")
    op.execute("CREATE INDEX IF NOT EXISTS idx_documents_binary_sha256 ON documents (binary_sha256);")

    # 2. Enforce at most one latest version per family via partial unique index
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_indexes WHERE indexname = 'uq_documents_family_single_latest'
            ) THEN
                -- Deduplicate any pre-existing multi-latest rows before adding unique index
                WITH ranked AS (
                    SELECT id,
                           ROW_NUMBER() OVER (
                               PARTITION BY document_family_id
                               ORDER BY COALESCE(major_version, 1) DESC,
                                        COALESCE(minor_version, 0) DESC,
                                        uploaded_at DESC NULLS LAST,
                                        id DESC
                           ) AS rn
                    FROM documents
                    WHERE document_family_id IS NOT NULL AND is_latest_version = TRUE
                )
                UPDATE documents d
                SET is_latest_version = FALSE
                FROM ranked r
                WHERE d.id = r.id AND r.rn > 1;

                CREATE UNIQUE INDEX uq_documents_family_single_latest
                ON documents (document_family_id)
                WHERE document_family_id IS NOT NULL AND is_latest_version = TRUE;
            END IF;
        END $$;
        """
    )

    # 3. Typed document_relations edge table (AMENDS, SUPERSEDES, REPEALS, CLARIFIES, etc.)
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS document_relations (
            id SERIAL PRIMARY KEY,
            source_doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            target_doc_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            relation_type VARCHAR(40) NOT NULL,
            effective_from DATE,
            effective_to DATE,
            confidence DOUBLE PRECISION,
            status VARCHAR(30) NOT NULL DEFAULT 'auto_pending',
            notes TEXT,
            verified_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
            verified_at TIMESTAMP,
            created_at TIMESTAMP NOT NULL DEFAULT NOW(),
            CONSTRAINT uq_doc_relation_edge UNIQUE (source_doc_id, target_doc_id, relation_type)
        );
        CREATE INDEX IF NOT EXISTS idx_doc_rel_source ON document_relations (source_doc_id);
        CREATE INDEX IF NOT EXISTS idx_doc_rel_target_status ON document_relations (target_doc_id, status);
        """
    )

    # 4. Bitemporal document_clauses table (FRBRoo / Akoma Ntoso eId component nodes)
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS document_clauses (
            id SERIAL PRIMARY KEY,
            document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            family_id INTEGER REFERENCES document_families(id) ON DELETE SET NULL,
            clause_key VARCHAR(120) NOT NULL,
            parent_clause_key VARCHAR(120),
            clause_order INTEGER NOT NULL DEFAULT 0,
            heading VARCHAR(500),
            content TEXT NOT NULL,
            valid_from DATE,
            valid_to DATE,
            tx_from TIMESTAMP NOT NULL DEFAULT NOW(),
            tx_to TIMESTAMP,
            status VARCHAR(30) NOT NULL DEFAULT 'active',
            amended_by_doc_id INTEGER REFERENCES documents(id) ON DELETE SET NULL
        );
        CREATE INDEX IF NOT EXISTS idx_doc_clause_doc ON document_clauses (document_id);
        CREATE INDEX IF NOT EXISTS idx_doc_clause_family_key ON document_clauses (family_id, clause_key);
        CREATE INDEX IF NOT EXISTS idx_doc_clause_validity ON document_clauses (family_id, valid_from, valid_to);
        """
    )

    # 5. Structured clause_amendments delta table
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS clause_amendments (
            id SERIAL PRIMARY KEY,
            relation_id INTEGER NOT NULL REFERENCES document_relations(id) ON DELETE CASCADE,
            target_clause_id INTEGER REFERENCES document_clauses(id) ON DELETE SET NULL,
            target_clause_ref VARCHAR(200),
            action_type VARCHAR(30) NOT NULL,
            old_text TEXT,
            new_text TEXT,
            impact_summary TEXT,
            old_text_verified BOOLEAN,
            created_at TIMESTAMP NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_clause_amend_rel ON clause_amendments (relation_id);
        CREATE INDEX IF NOT EXISTS idx_clause_amend_target ON clause_amendments (target_clause_id);
        """
    )

    # 6. 4x16-bit SimHash LSH buckets table for O(1) near-duplicate lookup
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS document_lsh_buckets (
            band_id SMALLINT NOT NULL,
            bucket_hash INTEGER NOT NULL,
            document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            PRIMARY KEY (band_id, bucket_hash, document_id)
        );
        CREATE INDEX IF NOT EXISTS idx_lsh_lookup ON document_lsh_buckets (band_id, bucket_hash);
        """
    )

    # 7. Partial unique indexes for exact deduplication (only if no existing collisions)
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_indexes WHERE indexname = 'uq_documents_binary_sha256') THEN
                CREATE UNIQUE INDEX uq_documents_binary_sha256
                ON documents (binary_sha256)
                WHERE binary_sha256 IS NOT NULL;
            END IF;
        EXCEPTION WHEN unique_violation THEN
            RAISE NOTICE 'Skipped uq_documents_binary_sha256 due to existing duplicates';
        END $$;
        """
    )


def downgrade():
    op.execute("DROP TABLE IF EXISTS document_lsh_buckets;")
    op.execute("DROP TABLE IF EXISTS clause_amendments;")
    op.execute("DROP TABLE IF EXISTS document_clauses;")
    op.execute("DROP TABLE IF EXISTS document_relations;")
    op.execute("DROP INDEX IF EXISTS uq_documents_family_single_latest;")
    op.execute("DROP INDEX IF EXISTS uq_documents_binary_sha256;")
    op.execute("DROP INDEX IF EXISTS idx_documents_binary_sha256;")
    op.execute("DROP INDEX IF EXISTS idx_documents_doc_nature;")
    op.execute("DROP INDEX IF EXISTS idx_documents_circular_number;")
    op.execute("DROP INDEX IF EXISTS idx_documents_effective_from;")
    op.execute(
        """
        ALTER TABLE documents
            DROP COLUMN IF EXISTS simhash,
            DROP COLUMN IF EXISTS binary_sha256,
            DROP COLUMN IF EXISTS doc_nature,
            DROP COLUMN IF EXISTS circular_number,
            DROP COLUMN IF EXISTS effective_to,
            DROP COLUMN IF EXISTS effective_from,
            DROP COLUMN IF EXISTS issued_date,
            DROP COLUMN IF EXISTS version_date,
            DROP COLUMN IF EXISTS minor_version,
            DROP COLUMN IF EXISTS major_version;
        """
    )
