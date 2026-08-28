"""One APIRouter per domain, aggregated here.

Shape from iKourepsou/backend/app/routers/__init__.py.  Routers stay thin: no
`select()` lives in this package - queries belong to app/repositories/, and
tests/test_no_raw_select.py enforces it.
"""

from fastapi import APIRouter

from app.routers import health

api_router = APIRouter()

api_router.include_router(health.router)
