from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from tests.e2e.pages.sighting_form_page import SightingFormPage


def _run_axe(page: Page):
    from axe_playwright_python.sync_playwright import Axe

    axe = Axe()
    return axe.run(page)


def _violations(results) -> list:
    if results is None:
        return []
    if isinstance(results, dict):
        return list(results.get("violations") or [])
    response = getattr(results, "response", None)
    if isinstance(response, dict):
        return list(response.get("violations") or [])
    if hasattr(results, "get"):
        return list(results.get("violations") or [])
    violations = getattr(results, "violations", None)
    if violations is None:
        return []
    return list(violations)


def _format_violations(results) -> str:
    violations = _violations(results)
    if not violations:
        return ""
    lines = []
    for v in violations:
        if isinstance(v, dict):
            impact = v.get("impact")
            vid = v.get("id")
            desc = v.get("description")
            nodes = len(v.get("nodes") or [])
        else:
            impact = getattr(v, "impact", None)
            vid = getattr(v, "id", None)
            desc = getattr(v, "description", None)
            nodes = len(getattr(v, "nodes", None) or [])
        lines.append(f"- [{impact}] {vid}: {desc} ({nodes} nÃ³s)")
    return "\n".join(lines)


@pytest.mark.accessibility
def test_sighting_form_has_no_axe_violations(page: Page, base_url: str) -> None:
    # Arrange
    sighting_page = SightingFormPage(page, base_url)

    # Act
    sighting_page.goto()
    results = _run_axe(page)

    # Assert
    violations = _violations(results)
    assert violations == [], _format_violations(results)


@pytest.mark.accessibility
def test_sighting_form_keyboard_navigation_reaches_submit(page: Page, base_url: str) -> None:
    # Arrange
    sighting_page = SightingFormPage(page, base_url)
    sighting_page.goto()
    skip_link = page.locator("a.skip-link")

    # Act
    expect(skip_link).to_have_attribute("href", "#conteudo-principal")
    skip_link.focus()
    page.keyboard.press("Tab")

    max_tabs = 30
    reached_submit = False
    for _ in range(max_tabs):
        page.keyboard.press("Tab")
        if sighting_page.submit_button().count() > 0:
            try:
                expect(sighting_page.submit_button()).to_be_focused(timeout=500)
                reached_submit = True
                break
            except AssertionError:
                continue

    # Assert
    assert reached_submit, "O foco não alcançou o botão 'Salvar avistamento' via Tab."


@pytest.mark.accessibility
def test_home_page_has_no_axe_violations(page: Page, base_url: str) -> None:
    # Arrange / Act
    page.goto(base_url)
    results = _run_axe(page)

    # Assert
    violations = _violations(results)
    assert violations == [], _format_violations(results)
