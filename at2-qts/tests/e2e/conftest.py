from __future__ import annotations

import os
from collections.abc import Iterator
from datetime import date, timedelta

import pytest
from faker import Faker

from tests.factories import SightingPayloadFactory


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.environ.get("BASE_URL", "http://127.0.0.1:8000").rstrip("/")


@pytest.fixture
def e2e_faker() -> Iterator[Faker]:
    faker = Faker("pt_BR")
    faker.seed_instance(54321)
    yield faker


@pytest.fixture
def e2e_sighting_factory(e2e_faker: Faker) -> Iterator[SightingPayloadFactory]:
    yield SightingPayloadFactory(faker=e2e_faker)


@pytest.fixture
def valid_sighting_form_data(e2e_sighting_factory: SightingPayloadFactory) -> dict[str, str]:
    past_date = (date.today() - timedelta(days=3)).isoformat()
    return e2e_sighting_factory.build_form_data(
        data=past_date,
        local="Estuário de Iguape - SP",
        quantidade_aves="12",
        observacoes="Avistamento registrado durante teste E2E.",
    )
