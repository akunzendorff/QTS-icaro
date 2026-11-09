from __future__ import annotations

import re
from datetime import date, timedelta

import pytest
from playwright.sync_api import Page, expect

from tests.e2e.pages.sighting_form_page import SightingFormPage


@pytest.mark.e2e
def test_researcher_can_register_sighting_from_ui(
    page: Page, base_url: str, valid_sighting_form_data: dict[str, str]
) -> None:
    # Arrange
    sighting_page = SightingFormPage(page, base_url)

    # Act
    sighting_page.goto()
    expect(sighting_page.heading()).to_be_visible()
    sighting_page.fill_form(valid_sighting_form_data)
    sighting_page.submit()

    # Assert
    sighting_page.expect_success()
    expect(page.get_by_role("link", name=re.compile(r"Registrar outro avistamento", re.I))).to_be_visible()


@pytest.mark.e2e
def test_form_shows_validation_feedback_for_future_date(page: Page, base_url: str) -> None:
    # Arrange
    sighting_page = SightingFormPage(page, base_url)
    future_date = (date.today() + timedelta(days=5)).isoformat()
    form_data = {
        "data": future_date,
        "local": "Cananéia - SP",
        "quantidade_aves": "3",
        "observacoes": "",
    }

    # Act
    sighting_page.goto()
    sighting_page.fill_form(form_data)
    sighting_page.submit()

    # Assert
    sighting_page.expect_validation_error()
    expect(page.locator("#data-erro")).to_be_visible()
    expect(page.locator("#data-erro")).to_contain_text(re.compile(r"não pode ser futura", re.I))


@pytest.mark.e2e
def test_home_navigation_to_form_uses_semantic_links(page: Page, base_url: str) -> None:
    # Arrange
    page.goto(base_url)

    # Act
    page.get_by_role("link", name=re.compile(r"Registrar novo avistamento", re.I)).click()

    # Assert
    expect(page).to_have_url(re.compile(r"/sightings/new"))
    expect(page.get_by_role("heading", name=re.compile(r"Registrar avistamento", re.I))).to_be_visible()
    expect(page.get_by_role("button", name=re.compile(r"Salvar avistamento", re.I))).to_be_visible()
