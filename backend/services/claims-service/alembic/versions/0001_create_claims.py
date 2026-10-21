"""create claims

Revision ID: 0001_claims
Revises:
Create Date: 2026-10-16
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_claims"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    claim_type = postgresql.ENUM("auto", "home", "health", "life", "other", name="claim_type")
    claim_status = postgresql.ENUM("submitted", "in_review", "approved", "rejected", name="claim_status")
    claim_type.create(op.get_bind(), checkfirst=True)
    claim_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "claims",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reference_number", sa.String(32), nullable=False),
        sa.Column("policy_number", sa.String(32), nullable=False),
        sa.Column("claim_type", postgresql.ENUM("auto", "home", "health", "life", "other", name="claim_type", create_type=False), nullable=False),
        sa.Column("incident_date", sa.Date(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("estimated_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM("submitted", "in_review", "approved", "rejected", name="claim_status", create_type=False),
            nullable=False,
        ),
        sa.Column("confirmation_message", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_claims_user_id", "claims", ["user_id"])
    op.create_index("ix_claims_user_created", "claims", ["user_id", "created_at"])
    op.create_index("ix_claims_status", "claims", ["status"])
    op.create_index("ix_claims_policy_number", "claims", ["policy_number"])
    op.create_index("ix_claims_reference", "claims", ["reference_number"], unique=True)

    op.create_table(
        "claim_documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("claim_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("claims.id", ondelete="CASCADE"), nullable=False),
        sa.Column("original_filename", sa.String(255), nullable=False),
        sa.Column("stored_filename", sa.String(255), nullable=False),
        sa.Column("content_type", sa.String(100), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_claim_documents_claim_id", "claim_documents", ["claim_id"])


def downgrade() -> None:
    op.drop_index("ix_claim_documents_claim_id", table_name="claim_documents")
    op.drop_table("claim_documents")
    op.drop_index("ix_claims_reference", table_name="claims")
    op.drop_index("ix_claims_policy_number", table_name="claims")
    op.drop_index("ix_claims_status", table_name="claims")
    op.drop_index("ix_claims_user_created", table_name="claims")
    op.drop_index("ix_claims_user_id", table_name="claims")
    op.drop_table("claims")
    op.execute("DROP TYPE IF EXISTS claim_status")
    op.execute("DROP TYPE IF EXISTS claim_type")