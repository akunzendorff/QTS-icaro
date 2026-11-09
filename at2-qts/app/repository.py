from __future__ import annotations

from typing import Protocol

from app.models import Sighting, SightingCreate


class SightingRepository(Protocol):
    def add(self, sighting: SightingCreate) -> Sighting: ...

    def list_all(self) -> list[Sighting]: ...

    def clear(self) -> None: ...


class InMemorySightingRepository:
    def __init__(self) -> None:
        self._items: list[Sighting] = []
        self._next_id = 1

    def add(self, sighting: SightingCreate) -> Sighting:
        record = Sighting(id=self._next_id, **sighting.model_dump())
        self._next_id += 1
        self._items.append(record)
        return record

    def list_all(self) -> list[Sighting]:
        return list(self._items)

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1


_repository = InMemorySightingRepository()


def get_sighting_repository() -> InMemorySightingRepository:
    return _repository
