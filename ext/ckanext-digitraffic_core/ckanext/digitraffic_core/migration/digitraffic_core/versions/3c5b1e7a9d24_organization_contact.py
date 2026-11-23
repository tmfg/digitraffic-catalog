"""Organisation contacts

Revision ID: 3c5b1e7a9d24
Revises: f1fe0e480f69
Create Date: 2026-11-19 12:00:00.000000

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "3c5b1e7a9d24"
down_revision = "f1fe0e480f69"
branch_labels = None
depends_on = None

ORGANIZATION_CONTACT_TABLE = "organization_contact"


def upgrade():
    op.create_table(
        ORGANIZATION_CONTACT_TABLE,
        sa.Column("id", sa.UnicodeText, primary_key=True),
        sa.Column(
            "organization_id",
            sa.UnicodeText,
            sa.ForeignKey("group.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("name", sa.UnicodeText, nullable=False),
        sa.Column("email", sa.UnicodeText, nullable=False),
        sa.Column("telephone", sa.UnicodeText),
        sa.Column("url", sa.UnicodeText),
        sa.Column("street_address", sa.UnicodeText),
        sa.Column("locality", sa.UnicodeText),
        sa.Column("postal_code", sa.UnicodeText),
        sa.Column("region", sa.UnicodeText),
        sa.Column("country", sa.UnicodeText),
        sa.Column(
            "identity_key",
            sa.UnicodeText,
            nullable=False,
            comment="Normalised name and e-mail; the same contact twice in one organisation is refused",
        ),
        sa.Column("created", sa.DateTime, nullable=False),
        sa.Column("modified", sa.DateTime, nullable=False),
        sa.UniqueConstraint(
            "organization_id",
            "identity_key",
            name="organization_contact_organization_id_identity_key_key",
        ),
    )


def downgrade():
    op.drop_table(ORGANIZATION_CONTACT_TABLE)
