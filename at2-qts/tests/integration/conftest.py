from __future__ import annotations

from collections.abc import Iterator
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import Sighting
from app.repository import InMemorySightingRepository, get_sighting_repository


@pytest.fixture
def integration_repository() -> Iterator[InMemorySightingRepository]:
    repo = InMemorySightingRepository()
    yield repo
    repo.clear()


@pytest.fixture
def client(integration_repository: InMemorySightingRepository) -> Iterator[TestClient]:
    app.dependency_overrides[get_sighting_repository] = lambda: integration_repository
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def mock_sighting_record() -> Iterator[Sighting]:
    record = Sighting(
        id=999,
        data=date(2026, 1, 15),
        local="Cananéia - SP",
        quantidade_aves=7,
        observacoes="Registro isolado para teste.",
    )
    yield record

