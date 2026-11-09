from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.dependencies import RepositoryDep
from app.models import Sighting, SightingCreate

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Guará Vivo - Registro de Avistamentos", version="0.1.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/sightings/new", response_class=HTMLResponse)
def new_sighting_form(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="sightings/new.html",
        context={"form": {}, "errors": {}, "error_summary": []},
    )


@app.get("/sightings/success", response_class=HTMLResponse)
def sighting_success(request: Request, id: int | None = None) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="sightings/success.html",
        context={"sighting_id": id},
    )


def _parse_form(
    data: str, local: str, quantidade_aves: str, observacoes: str | None
) -> tuple[dict[str, object], dict[str, str], list[str]]:
    form = {
        "data": data,
        "local": local,
        "quantidade_aves": quantidade_aves,
        "observacoes": observacoes or "",
    }
    errors: dict[str, str] = {}
    summary: list[str] = []

    if not data:
        errors["data"] = "Informe a data do avistamento."
    if not local or not local.strip():
        errors["local"] = "Informe o local do avistamento."
    if not quantidade_aves:
        errors["quantidade_aves"] = "Informe a quantidade de aves."

    try:
        parsed_date = date.fromisoformat(data) if data else None
    except ValueError:
        parsed_date = None
        if "data" not in errors:
            errors["data"] = "Data inválida. Use o formato AAAA-MM-DD."

    try:
        parsed_qty = int(quantidade_aves) if quantidade_aves else None
    except ValueError:
        parsed_qty = None
        if "quantidade_aves" not in errors:
            errors["quantidade_aves"] = "Quantidade deve ser um número inteiro."

    payload: dict[str, object] = {
        "data": parsed_date,
        "local": local,
        "quantidade_aves": parsed_qty,
        "observacoes": observacoes,
    }

    if not errors and parsed_date is not None and parsed_qty is not None:
        try:
            SightingCreate.model_validate(payload)
        except ValidationError as exc:
            for err in exc.errors():
                loc = str(err["loc"][0]) if err.get("loc") else "form"
                msg = err.get("msg", "Valor inválido.")
                if loc == "data" and "futura" in msg.lower():
                    msg = "A data do avistamento não pode ser futura."
                errors[loc] = msg

    for field in ("data", "local", "quantidade_aves", "observacoes"):
        if field in errors:
            summary.append(errors[field])
    return payload, errors, summary


@app.post("/sightings", response_class=HTMLResponse)
def create_sighting_form(
    request: Request,
    repository: RepositoryDep,
    data: Annotated[str, Form()] = "",
    local: Annotated[str, Form()] = "",
    quantidade_aves: Annotated[str, Form()] = "",
    observacoes: Annotated[str | None, Form()] = None,
) -> HTMLResponse:
    payload, errors, summary = _parse_form(data, local, quantidade_aves, observacoes)
    form = {
        "data": data,
        "local": local,
        "quantidade_aves": quantidade_aves,
        "observacoes": observacoes or "",
    }
    if errors:
        return templates.TemplateResponse(
            request=request,
            name="sightings/new.html",
            context={"form": form, "errors": errors, "error_summary": summary},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    sighting = SightingCreate.model_validate(payload)
    record = repository.add(sighting)
    return RedirectResponse(
        url=f"/sightings/success?id={record.id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@app.post("/api/sightings", response_model=Sighting, status_code=status.HTTP_201_CREATED)
def create_sighting_api(payload: SightingCreate, repository: RepositoryDep) -> Sighting:
    return repository.add(payload)
