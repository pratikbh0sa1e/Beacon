"""Add HNSW vector index, embedding_model tracking, and GIN tsvector index for hybrid RRF search.

Revision ID: add_hybrid_hnsw_gin
Revises: 8da7e84fb657
Create Date: 2026-12-27
"""
from alembic import op


revision = "add_hybrid_hnsw_gin"
down_revision = "8da7e84fb657"
branch_labels = None
depends_on = None


def upgrade():
    # Track which embedding model generated each vector to prevent cross-model space collisions
    op.execute(
        """
        ALTER TABLE document_embeddings
        ADD COLUMN IF NOT EXISTS embedding_model VARCHAR(128) DEFAULT 'models/embedding-001';
        """
    )

    # HNSW approximate nearest neighbor index for fast O(log N) cosine similarity search
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_document_embeddings_hnsw_cosine
        ON document_embeddings
        USING hnsw (embedding vector_cosine_ops)
        WITH (m = 16, ef_construction = 64);
        """
    )

    # Generated tsvector column + GIN index for true corpus-wide full-text search (paired with dense via RRF)
    op.execute(
        """
        ALTER TABLE document_embeddings
        ADD COLUMN IF NOT EXISTS search_vector tsvector
        GENERATED ALWAYS AS (to_tsvector('english', coalesce(chunk_text, ''))) STORED;
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_document_embeddings_search_vector_gin
        ON document_embeddings
        USING gin (search_vector);
        """
    )


def downgrade():
    op.execute("DROP INDEX IF EXISTS idx_document_embeddings_search_vector_gin;")
    op.execute("ALTER TABLE document_embeddings DROP COLUMN IF EXISTS search_vector;")
    op.execute("DROP INDEX IF EXISTS idx_document_embeddings_hnsw_cosine;")
    op.execute("ALTER TABLE document_embeddings DROP COLUMN IF EXISTS embedding_model;")
