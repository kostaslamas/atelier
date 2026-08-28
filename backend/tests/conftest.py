"""Fixtures.

Shape from fa_passkeys/tests/conftest.py, the only complete pytest+TestClient
fixture set in the surrounding tree.  Milestone 0 needs no database, so the
client fixture builds the app without touching Postgres; a `db` fixture with
transactional rollback arrives with the first models in milestone 1.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

BACKEND_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def client(app) -> Iterator[TestClient]:
    with TestClient(app) as c:
        yield c
