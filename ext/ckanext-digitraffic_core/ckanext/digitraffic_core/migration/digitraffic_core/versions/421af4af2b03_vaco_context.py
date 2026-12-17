"""VACO context of each resource sent to VACO

A resource gets its row when LDK first sends it to VACO, with its own id as the context. The FINAP
migration writes FINAP's context for the resources FINAP sent to VACO.

Revision ID: 421af4af2b03
Revises: f6dd21517de1
Create Date: 2026-12-15 10:58:41.934783

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '421af4af2b03'
down_revision = 'f6dd21517de1'
branch_labels = None
depends_on = None

VACO_CONTEXT_TABLE = "vaco_context"


def upgrade():
    op.create_table(
        VACO_CONTEXT_TABLE,
        # The id of a CKAN resource, without a foreign key to CKAN's table
        sa.Column("resource_id", sa.Text, primary_key=True),
        sa.Column("context", sa.Text, nullable=False, unique=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )


def downgrade():
    op.drop_table(VACO_CONTEXT_TABLE)
