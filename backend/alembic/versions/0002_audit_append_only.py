"""The application role can add audit events and read them, but not change or delete them.

Erasing a lead still clears its reference: PostgreSQL runs ON DELETE SET NULL as the table's owner.

Revision ID: 0002
Revises: 0001
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# The role comes from deploy/postgres/initdb; a database without it has nothing to restrict.
_IF_ROLE = "DO $$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'lead_app') THEN {} END IF; END $$"


def upgrade() -> None:
    op.execute(_IF_ROLE.format("REVOKE UPDATE, DELETE ON audit_events FROM lead_app;"))


def downgrade() -> None:
    op.execute(_IF_ROLE.format("GRANT UPDATE, DELETE ON audit_events TO lead_app;"))
