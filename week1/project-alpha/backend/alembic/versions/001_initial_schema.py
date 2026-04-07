"""Initial schema: tickets, tags, ticket_tags and indexes.

Revision ID: 001_initial
Revises:
Create Date: 2026-04-05

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tickets",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.String(length=20),
            nullable=False,
            server_default="pending",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=True,
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("status IN ('pending', 'completed')", name="check_status"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tickets_title", "tickets", ["title"], unique=False)
    op.create_index("ix_tickets_status", "tickets", ["status"], unique=False)
    op.execute("CREATE INDEX idx_tickets_created_at ON tickets (created_at DESC);")
    op.execute(
        """
        CREATE INDEX idx_tickets_title_search ON tickets
        USING gin (to_tsvector('english', title));
        """
    )

    op.create_table(
        "tags",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("color", sa.String(length=7), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "ticket_tags",
        sa.Column("ticket_id", sa.BigInteger(), nullable=False),
        sa.Column("tag_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(["tag_id"], ["tags.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["ticket_id"], ["tickets.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("ticket_id", "tag_id"),
    )
    op.create_index("ix_ticket_tags_ticket_id", "ticket_tags", ["ticket_id"], unique=False)
    op.create_index("ix_ticket_tags_tag_id", "ticket_tags", ["tag_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_ticket_tags_tag_id", table_name="ticket_tags")
    op.drop_index("ix_ticket_tags_ticket_id", table_name="ticket_tags")
    op.drop_table("ticket_tags")

    op.drop_table("tags")

    op.execute("DROP INDEX IF EXISTS idx_tickets_title_search;")
    op.execute("DROP INDEX IF EXISTS idx_tickets_created_at;")
    op.drop_index("ix_tickets_status", table_name="tickets")
    op.drop_index("ix_tickets_title", table_name="tickets")
    op.drop_table("tickets")
