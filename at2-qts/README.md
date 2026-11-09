# Guará Vivo — AT2 (Qualidade e Teste de Software)

Módulo web simplificado para registro manual de avistamentos de guarás-vermelhos (*Eudocimus ruber*) no Vale do Ribeira e Lagamar (domínio Guará Vivo / Kunz BioTech).

## Requisitos

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Setup

```powershell
uv sync
uv run playwright install
```

## Execução

```powershell
uv run uvicorn app.main:app --reload
```

## Testes

```powershell
uv run pytest -m integration
uv run pytest -m e2e
uv run pytest -m accessibility
uv run locust -f locustfile.py
```
