import sqlalchemy as sa
from ckan.plugins import toolkit


class VacoContext(toolkit.BaseModel):
    """The VACO context a resource is sent with"""

    __tablename__ = "vaco_context"
    # No foreign key to `resource`: CKAN's core tables are not referenced from extension tables
    resource_id = sa.Column("resource_id", sa.Text, primary_key=True)
    context = sa.Column("context", sa.Text, nullable=False, unique=True)
    created_at = sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
    )
