from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from faker import Faker

fake = Faker("pt_BR")


@dataclass(slots=True)
class SightingPayloadFactory:
    faker: Faker

    def build(self, **overrides: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "data": (date.today() - timedelta(days=self.faker.random_int(min=0, max=365))).isoformat(),
            "local": f"{self.faker.city()} - {self.faker.estado_sigla()}",
            "quantidade_aves": self.faker.random_int(min=1, max=500),
            "observacoes": self.faker.sentence(nb_words=10),
        }
        payload.update(overrides)
        return payload

    def build_invalid_future_date(self, **overrides: Any) -> dict[str, Any]:
        return self.build(
            data=(date.today() + timedelta(days=2)).isoformat(),
            **overrides,
        )

    def build_form_data(self, **overrides: Any) -> dict[str, str]:
        payload = self.build(**overrides)
        return {
            "data": str(payload["data"]),
            "local": str(payload["local"]),
            "quantidade_aves": str(payload["quantidade_aves"]),
            "observacoes": str(payload.get("observacoes") or ""),
        }
