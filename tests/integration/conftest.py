from collections.abc import Iterator
from datetime import datetime

import pytest
import respx
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import Settings
from app.infrastructure.database import create_session_factory
from app.main import create_app
from tests.fakes import FixedClock
from tests.integration.api_helpers import CARRIER_API_KEY, CARRIER_API_URL

NOW = datetime(2026, 11, 15, 12, 0)


@pytest.fixture
def carrier_api() -> Iterator[respx.MockRouter]:
    """Fake carrier HTTP API; tests define its responses per route."""
    with respx.mock(base_url=CARRIER_API_URL, assert_all_called=False) as router:
        yield router


@pytest.fixture
def client(carrier_api: respx.MockRouter) -> Iterator[TestClient]:
    """Whole application with an in-memory database, the fake carrier and a fixed clock."""
    settings = Settings(
        database_url="sqlite://",
        carrier_api_url=CARRIER_API_URL,
        carrier_api_key=CARRIER_API_KEY,
    )
    with TestClient(create_app(settings=settings, clock=FixedClock(NOW))) as test_client:
        yield test_client


@pytest.fixture
def session() -> Iterator[Session]:
    with create_session_factory("sqlite://")() as db_session:
        yield db_session
