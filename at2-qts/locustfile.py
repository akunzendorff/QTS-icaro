from __future__ import annotations

import random
from datetime import date, timedelta

from locust import HttpUser, between, task


LOCATIONS = [
    "Estuário de Cananéia - SP",
    "Ilha do Cardoso - SP",
    "Estuário de Iguape - SP",
    "Parque Estadual Intervales - SP",
    "Ilha Comprida - SP",
    "Barra do Ribeira - SP",
]


def _past_date() -> str:
    days_ago = random.randint(0, 365)
    return (date.today() - timedelta(days=days_ago)).isoformat()


def _sighting_payload() -> dict[str, object]:
    return {
        "data": _past_date(),
        "local": random.choice(LOCATIONS),
        "quantidade_aves": random.randint(1, 200),
        "observacoes": random.choice(
            [
                "Grupo forrageando na maré baixa.",
                "Indivíduos em repouso no manguezal.",
                "Observação durante monitoramento de rotina.",
                "",
            ]
        ),
    }


def _sighting_form_data() -> dict[str, str]:
    payload = _sighting_payload()
    return {
        "data": str(payload["data"]),
        "local": str(payload["local"]),
        "quantidade_aves": str(payload["quantidade_aves"]),
        "observacoes": str(payload.get("observacoes") or ""),
    }


class GuaraVivoUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def browse_home(self) -> None:
        with self.client.get("/", name="UI: GET /", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Status inesperado: {response.status_code}")

    @task(3)
    def open_registration_form(self) -> None:
        with self.client.get(
            "/sightings/new", name="UI: GET /sightings/new", catch_response=True
        ) as response:
            if response.status_code != 200:
                response.failure(f"Status inesperado: {response.status_code}")

    @task(2)
    def submit_registration_form(self) -> None:
        form_data = _sighting_form_data()
        with self.client.post(
            "/sightings",
            data=form_data,
            name="UI: POST /sightings",
            allow_redirects=True,
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure(f"Status inesperado após redirect: {response.status_code}")
            elif "/sightings/success" not in response.url and "registrado" not in response.text.lower():
                response.failure("Resposta não indica sucesso do cadastro.")

    @task(4)
    def create_sighting_api(self) -> None:
        payload = _sighting_payload()
        with self.client.post(
            "/api/sightings",
            json=payload,
            name="API: POST /api/sightings",
            catch_response=True,
        ) as response:
            if response.status_code != 201:
                response.failure(f"Status inesperado: {response.status_code}")
                return
            try:
                body = response.json()
            except Exception as exc:
                response.failure(f"JSON inválido: {exc}")
                return
            if "id" not in body:
                response.failure("Resposta sem 'id'.")

    @task(1)
    def health_check(self) -> None:
        with self.client.get("/health", name="API: GET /health", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Status inesperado: {response.status_code}")
            elif response.json().get("status") != "ok":
                response.failure("Healthcheck inesperado.")
