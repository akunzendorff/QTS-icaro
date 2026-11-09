from __future__ import annotations

from collections.abc import Iterator

import pytest
from faker import Faker

from app.repository import InMemorySightingRepository, get_sighting_repository
from tests.factories import SightingPayloadFactory


@pytest.fixture
def faker_pt_br() -> Iterator[Faker]:
    faker = Faker("pt_BR")
    Faker.seed(12345)
    faker.seed_instance(12345)
    yield faker


@pytest.fixture
def sighting_factory(faker_pt_br: Faker) -> Iterator[SightingPayloadFactory]:
    factory = SightingPayloadFactory(faker=faker_pt_br)
    yield factory


@pytest.fixture
def fresh_repository() -> Iterator[InMemorySightingRepository]:
    repo = get_sighting_repository()
    repo.clear()
    yield repo
    repo.clear()
