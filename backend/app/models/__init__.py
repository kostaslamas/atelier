"""Re-exported so `from app.models import *` gives alembic the full metadata."""

from app.models.base import TenantMixin, TimestampMixin, UUIDModel

__all__ = ["TenantMixin", "TimestampMixin", "UUIDModel"]
