from __future__ import annotations

import re

from playwright.sync_api import Page, expect


class SightingFormPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url
        self.path = "/sightings/new"

    def goto(self) -> None:
        self.page.goto(f"{self.base_url}{self.path}")

    def heading(self):
        return self.page.get_by_role("heading", name=re.compile(r"Registrar avistamento", re.I))

    def date_input(self):
        return self.page.get_by_label(re.compile(r"Data do avistamento", re.I))

    def local_input(self):
        return self.page.get_by_label(re.compile(r"Local", re.I)).first

    def quantity_input(self):
        return self.page.get_by_label(re.compile(r"Quantidade de aves", re.I))

    def observations_input(self):
        return self.page.get_by_label(re.compile(r"Observações", re.I))

    def submit_button(self):
        return self.page.get_by_role("button", name=re.compile(r"Salvar avistamento", re.I))

    def cancel_link(self):
        return self.page.get_by_role("link", name=re.compile(r"Cancelar", re.I))

    def fill_form(self, data: dict[str, str]) -> None:
        self.date_input().fill(data["data"])
        self.local_input().fill(data["local"])
        self.quantity_input().fill(data["quantidade_aves"])
        if data.get("observacoes"):
            self.observations_input().fill(data["observacoes"])

    def submit(self) -> None:
        self.submit_button().click()

    def expect_validation_error(self) -> None:
        alert = self.page.get_by_role("alert")
        expect(alert).to_be_visible()
        expect(alert).to_contain_text(re.compile(r"erros no formulário", re.I))

    def expect_success(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/sightings/success"))
        expect(
            self.page.get_by_role("heading", name=re.compile(r"registrado com sucesso", re.I))
        ).to_be_visible()
        expect(self.page.get_by_text(re.compile(r"registro foi salvo", re.I))).to_be_visible()

    def main_content(self):
        return self.page.locator("#conteudo-principal")
