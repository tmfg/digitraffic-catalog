import datetime

import sqlalchemy as sa
from ckan.model.types import make_uuid
from ckan.plugins import toolkit
from ckanext.digitraffic_core.organization_contacts.contact_kind import ContactKind

KIND_TYPE_NAME = "organization_contact_kind"


def _utcnow() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class OrganizationContactRow(toolkit.BaseModel):
    """
    Persistence shape of an organisation contact; used only by `OrganizationContactRepository`.
    """

    __tablename__ = "organization_contact"
    __table_args__ = (
        sa.UniqueConstraint(
            "organization_id",
            "identity_key",
            name="organization_contact_organization_id_identity_key_key",
        ),
        sa.CheckConstraint(
            "kind = 'individual' OR affiliation_id IS NULL",
            name="organization_contact_affiliation_only_for_individual",
        ),
    )

    id = sa.Column("id", sa.UnicodeText, primary_key=True, default=make_uuid)
    organization_id = sa.Column(
        "organization_id",
        sa.UnicodeText,
        sa.ForeignKey("group.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    kind = sa.Column(
        "kind",
        sa.Enum(ContactKind, name=KIND_TYPE_NAME, values_callable=lambda kinds: [kind.value for kind in kinds]),
        nullable=False,
        default=ContactKind.ORGANIZATION,
    )
    name = sa.Column("name", sa.UnicodeText, nullable=False)
    email = sa.Column("email", sa.UnicodeText, nullable=False)
    telephone = sa.Column("telephone", sa.UnicodeText)
    url = sa.Column("url", sa.UnicodeText)
    street_address = sa.Column("street_address", sa.UnicodeText)
    locality = sa.Column("locality", sa.UnicodeText)
    postal_code = sa.Column("postal_code", sa.UnicodeText)
    region = sa.Column("region", sa.UnicodeText)
    country = sa.Column("country", sa.UnicodeText)
    affiliation_id = sa.Column(
        "affiliation_id", sa.UnicodeText, sa.ForeignKey("group.id", ondelete="SET NULL"), nullable=True
    )
    identity_key = sa.Column("identity_key", sa.UnicodeText, nullable=False)
    created = sa.Column("created", sa.DateTime, nullable=False, default=_utcnow)
    modified = sa.Column(
        "modified", sa.DateTime, nullable=False, default=_utcnow, onupdate=_utcnow
    )
