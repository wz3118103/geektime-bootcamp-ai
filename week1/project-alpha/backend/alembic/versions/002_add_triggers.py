"""Triggers for tickets.updated_at and tickets.completed_at.

Revision ID: 002_triggers
Revises: 001_initial
Create Date: 2026-04-05

"""

from typing import Sequence, Union

from alembic import op

revision: str = "002_triggers"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        """
        CREATE TRIGGER update_tickets_updated_at
            BEFORE UPDATE ON tickets
            FOR EACH ROW
            EXECUTE PROCEDURE update_updated_at_column();
        """
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION set_completed_at()
        RETURNS TRIGGER AS $$
        BEGIN
            IF NEW.status = 'completed' AND OLD.status != 'completed' THEN
                NEW.completed_at = CURRENT_TIMESTAMP;
            ELSIF NEW.status = 'pending' AND OLD.status = 'completed' THEN
                NEW.completed_at = NULL;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trigger_set_completed_at
            BEFORE UPDATE ON tickets
            FOR EACH ROW
            EXECUTE PROCEDURE set_completed_at();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trigger_set_completed_at ON tickets;")
    op.execute("DROP TRIGGER IF EXISTS update_tickets_updated_at ON tickets;")
    op.execute("DROP FUNCTION IF EXISTS set_completed_at();")
    op.execute("DROP FUNCTION IF EXISTS update_updated_at_column();")
