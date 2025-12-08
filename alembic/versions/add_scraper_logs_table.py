"""add scraper logs table

Revision ID: add_scraper_logs
Revises: merge_ocr_and_password_heads
Create Date: 2024-12-08 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB


# revision identifiers, used by Alembic.
revision = 'add_scraper_logs'
down_revision = 'merge_ocr_password'
branch_labels = None
depends_on = None


def upgrade():
    """Create scraper_logs table"""
    op.create_table(
        'scraper_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('query', sa.String(length=500), nullable=False),
        sa.Column('source', sa.String(length=50), nullable=False),
        sa.Column('pdfs_found', sa.Integer(), default=0),
        sa.Column('pdfs_processed', sa.Integer(), default=0),
        sa.Column('from_cache', sa.Boolean(), default=False),
        sa.Column('processing_time', sa.Float(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('scraper_metadata', JSONB, nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for better query performance
    op.create_index('ix_scraper_logs_user_id', 'scraper_logs', ['user_id'])
    op.create_index('ix_scraper_logs_query', 'scraper_logs', ['query'])
    op.create_index('ix_scraper_logs_source', 'scraper_logs', ['source'])
    op.create_index('ix_scraper_logs_from_cache', 'scraper_logs', ['from_cache'])
    op.create_index('ix_scraper_logs_status', 'scraper_logs', ['status'])
    op.create_index('ix_scraper_logs_created_at', 'scraper_logs', ['created_at'])


def downgrade():
    """Drop scraper_logs table"""
    op.drop_index('ix_scraper_logs_created_at', table_name='scraper_logs')
    op.drop_index('ix_scraper_logs_status', table_name='scraper_logs')
    op.drop_index('ix_scraper_logs_from_cache', table_name='scraper_logs')
    op.drop_index('ix_scraper_logs_source', table_name='scraper_logs')
    op.drop_index('ix_scraper_logs_query', table_name='scraper_logs')
    op.drop_index('ix_scraper_logs_user_id', table_name='scraper_logs')
    op.drop_table('scraper_logs')
