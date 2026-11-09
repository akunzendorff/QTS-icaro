from datetime import date
from typing import Annotated

from pydantic import BaseModel, Field, field_validator


class SightingCreate(BaseModel):
    data: date = Field(..., description="Data do avistamento (YYYY-MM-DD)")
    local: Annotated[str, Field(min_length=3, max_length=200, description="Local do avistamento")]
    quantidade_aves: Annotated[int, Field(ge=1, le=10000, description="Quantidade de aves")]
    observacoes: Annotated[str | None, Field(default=None, max_length=1000)] = None

    @field_validator("data")
    @classmethod
    def data_nao_futura(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("A data do avistamento não pode ser futura.")
        return value

    @field_validator("observacoes")
    @classmethod
    def observacoes_normalizadas(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped if stripped else None


class Sighting(SightingCreate):
    id: int
