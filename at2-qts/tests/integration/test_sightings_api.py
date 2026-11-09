from __future__ import annotations

from datetime import date, timedelta
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import Sighting, SightingCreate
from app.repository import InMemorySightingRepository, get_sighting_repository
from tests.factories import SightingPayloadFactory


@pytest.mark.integration
def test_health_returns_ok(client: TestClient) -> None:
    # Arrange
    # (client fixture provides isolated app + repository override)

    # Act
    response = client.get("/health")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.integration
def test_create_sighting_api_persists_with_valid_payload(
    client: TestClient,
    integration_repository: InMemorySightingRepository,
    sighting_factory: SightingPayloadFactory,
) -> None:
    # Arrange
    payload = sighting_factory.build(local="Ilha do Cardoso - SP", quantidade_aves=14)

    # Act
    response = client.post("/api/sightings", json=payload)

    # Assert
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["local"] == "Ilha do Cardoso - SP"
    assert body["quantidade_aves"] == 14
    assert len(integration_repository.list_all()) == 1


@pytest.mark.integration
def test_create_sighting_api_rejects_future_date(
    client: TestClient,
    sighting_factory: SightingPayloadFactory,
) -> None:
    # Arrange
    payload = sighting_factory.build_invalid_future_date()

    # Act
    response = client.post("/api/sightings", json=payload)

    # Assert
    assert response.status_code == 422
    detail = response.json().get("detail", [])
    assert any("futura" in str(item).lower() or "data" in str(item).lower() for item in detail)


@pytest.mark.integration
def test_create_sighting_api_rejects_invalid_quantity(
    client: TestClient,
    sighting_factory: SightingPayloadFactory,
) -> None:
    # Arrange
    payload = sighting_factory.build(quantidade_aves=0)

    # Act
    response = client.post("/api/sightings", json=payload)

    # Assert
    assert response.status_code == 422


@pytest.mark.integration
def test_create_sighting_api_isolates_repository_with_mocker_patch(
    mocker,
    sighting_factory: SightingPayloadFactory,
    mock_sighting_record: Sighting,
) -> None:
    # Arrange
    payload = sighting_factory.build(local="Registro Dublado - SP")
    mocked_repo = MagicMock()
    mocked_repo.add.return_value = mock_sighting_record
    mocker.patch("app.dependencies.get_sighting_repository", return_value=mocked_repo)
    app.dependency_overrides[get_sighting_repository] = lambda: mocked_repo

    try:
        with TestClient(app) as client:
            # Act
            response = client.post("/api/sightings", json=payload)

        # Assert
        assert response.status_code == 201
        assert response.json()["id"] == 999
        mocked_repo.add.assert_called_once()
        arg = mocked_repo.add.call_args.args[0]
        assert isinstance(arg, SightingCreate)
        assert arg.local == "Registro Dublado - SP"
    finally:
        app.dependency_overrides.clear()


@pytest.mark.integration
def test_create_sighting_form_success_redirects_and_stores(
    client: TestClient,
    integration_repository: InMemorySightingRepository,
    sighting_factory: SightingPayloadFactory,
) -> None:
    # Arrange
    form_data = sighting_factory.build_form_data(observacoes="Observação via formulário")

    # Act
    response = client.post("/sightings", data=form_data, follow_redirects=False)

    # Assert
    assert response.status_code == 303
    assert response.headers["location"].startswith("/sightings/success?id=")
    stored = integration_repository.list_all()
    assert len(stored) == 1
    assert stored[0].observacoes == "Observação via formulário"


@pytest.mark.integration
def test_create_sighting_form_validation_error_renders_feedback(
    client: TestClient,
    sighting_factory: SightingPayloadFactory,
) -> None:
    # Arrange
    form_data = sighting_factory.build_form_data(
        data=(date.today() + timedelta(days=1)).isoformat()
    )

    # Act
    response = client.post("/sightings", data=form_data, follow_redirects=False)

    # Assert
    assert response.status_code == 400
    html = response.text
    assert "Há erros no formulário" in html
    assert "futura" in html.lower()
    assert 'aria-invalid="true"' in html


@pytest.mark.integration
def test_new_sighting_form_renders_accessible_fields(client: TestClient) -> None:
    # Arrange
    # (no precondition)

    # Act
    response = client.get("/sightings/new")

    # Assert
    assert response.status_code == 200
    html = response.text
    assert 'lang="pt-BR"' in html
    assert 'for="data"' in html
    assert 'for="local"' in html
    assert 'for="quantidade_aves"' in html
    assert 'id="conteudo-principal"' in html
