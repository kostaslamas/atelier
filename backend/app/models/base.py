"""Shared model mixins.

UUID primary keys with a Postgres server default, and timestamps the database
fills in - so a row written by a migration or by psql looks like a row written
by the app.
"""

import uuid
from datetime import datetime

from sqlalchemy import text
from sqlmodel import Field, SQLModel

__all__ = ["TenantMixin", "TimestampMixin", "UUIDModel"]


class UUIDModel(SQLModel):
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        sa_column_kwargs={"server_default": text("gen_random_uuid()")},
    )


class TimestampMixin(SQLModel):
    created_at: datetime | None = Field(
        default=None, sa_column_kwargs={"server_default": text("now()")}
    )
    updated_at: datetime | None = Field(default=None, sa_column_kwargs={"onupdate": text("now()")})


class TenantMixin(SQLModel):
    """Every tenant-scoped table carries this.

    The column is only half the isolation: the other half is a composite unique
    on (id, tenant_id) plus composite foreign keys, so a cross-tenant graft is
    rejected by Postgres rather than by a reviewer.  See app/dependencies.
    """

    tenant_id: uuid.UUID = Field(foreign_key="tenant.id", index=True, nullable=False)
