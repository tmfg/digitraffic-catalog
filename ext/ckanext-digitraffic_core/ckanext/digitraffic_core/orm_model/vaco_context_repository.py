"""The repository of VACO contexts."""

from __future__ import annotations

from typing import Optional

import sqlalchemy as sa
from ckan.types import AlchemySession
from ckanext.digitraffic_core.orm_model.vaco_context import VacoContext
from sqlalchemy.dialects.postgresql import insert


class VacoContextRepository:
    """
    SQLAlchemy over the `vaco_context` table: the context each resource is sent to VACO with.

    Writes are flushed, never committed: the caller owns the transaction.
    """

    def __init__(self, session: AlchemySession):
        self._session = session

    def find_context(self, resource_id: str) -> Optional[str]:
        """The resource's stored context, or None when it has none."""
        return self._session.execute(
            sa.select(VacoContext.context).where(VacoContext.resource_id == resource_id)
        ).scalar_one_or_none()

    def assign_context(self, resource_id: str) -> str:
        """
        The resource's stored context. A resource without one gets its own id, stored here.

        Two concurrent sends of one resource end up with the same row. A clash on `context`, another
        resource already using this resource's id as its context, raises `IntegrityError`.
        """
        context = self.find_context(resource_id)
        if context is not None:
            return context
        self._session.execute(
            insert(VacoContext)
            .values(resource_id=resource_id, context=resource_id)
            .on_conflict_do_nothing(index_elements=[VacoContext.resource_id])
        )
        context = self.find_context(resource_id)
        assert context is not None
        return context
