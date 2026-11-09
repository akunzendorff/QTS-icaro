# PRD — Guará Vivo (Módulo de Registro de Avistamentos)
**Projeto:** AT2 — Qualidade e Teste de Software  
**Domínio:** Guará Vivo (Kunz BioTech) — monitoramento ambiental e proteção de *Eudocimus ruber* (guará-vermelho) no Vale do Ribeira e Lagamar  
**Escopo desta entrega:** módulo web simplificado para registro manual de avistamentos por pesquisadores.

## 1. Objetivo
Permitir que pesquisadores registrem avistamentos de guarás-vermelhos por meio de uma interface web acessível e de uma API HTTP validada, servindo como base para testes de integração, E2E, acessibilidade e carga.

## 2. Fora de escopo
- Visão computacional, IoT, autenticação/autorização, banco de dados persistente em produção.
- Relatórios analíticos, mapas, importação em lote.
- Neste módulo, a persistência é **em memória** (lista/serviço de repositório), suficiente para o escopo de testes.

## 3. Usuários e casos de uso
- **Pesquisador(a):** acessa a interface, preenche o formulário de avistamento e confirma o registro.
- **Cliente automatizado/testes:** consome a API para cadastrar avistamentos com validação.

**Fluxo principal (UI):** acessar página inicial → abrir formulário → informar dados → submeter → visualizar confirmação (ou erros de validação).

## 4. Modelo de dados — Avistamento
| Campo | Tipo | Obrigatório | Regras |
|---|---|---:|---|
| `data` | date (`YYYY-MM-DD`) | Sim | Data do avistamento; não pode ser futura (validação de negócio/entrada). |
| `local` | string | Sim | 3–200 caracteres; localidade/referência no Vale do Ribeira/Lagamar. |
| `quantidade_aves` | integer | Sim | `>= 1` e `<= 10000` (limite razoável para o formulário). |
| `observacoes` | string | Não | 0–1000 caracteres; observações gerais. |

## 5. Rotas e interface

### 5.1 Interface Web (Jinja2/HTML)
| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Página inicial com navegação para o cadastro. |
| GET | `/sightings/new` | Formulário de cadastro de avistamento. |
| POST | `/sightings` | Processa o formulário; em sucesso redireciona/retorna confirmação; em erro reexibe formulário com mensagens. |
| GET | `/sightings/success` | Página de confirmação (após cadastro bem-sucedido). |

**Elementos de UI (formulário):** campos rotulados para data, local, quantidade e observações; botão de envio; mensagens de erro claras e associadas aos campos; feedback de sucesso.

### 5.2 API (JSON)
| Método | Rota | Corpo/Resposta | Códigos |
|---|---|---|---|
| GET | `/health` | `{"status":"ok"}` | 200 |
| POST | `/api/sightings` | JSON do avistamento | 201 criado (retorna registro com `id`), 422 validação (Pydantic/FastAPI) |

**Exemplo de payload (POST `/api/sightings`):**
```json
{
  "data": "2026-05-10",
  "local": "Estuário de Cananéia, SP",
  "quantidade_aves": 12,
  "observacoes": "Grupo forrageando na maré baixa."
}
```

## 6. Requisitos funcionais
- **RF1:** O sistema deve permitir cadastrar um avistamento com data, local, quantidade de aves e observações.
- **RF2:** O sistema deve validar campos obrigatórios e restrições (tipos, limites, data não futura).
- **RF3:** O sistema deve exibir confirmação de cadastro na interface web.
- **RF4:** A API deve retornar erros de validação padronizados (422) para entradas inválidas.
- **RF5:** O registro deve ser armazenado via componente de repositório (em memória), permitindo substituição/mocking em testes.

## 7. Requisitos não funcionais
- **RNF1 — Acessibilidade:** HTML semântico, idioma (`lang="pt-BR"`), labels associados, landmarks (`header/main/footer`), foco visível, navegação por teclado funcional, contraste adequado; auditoria automatizada com Axe-core sem violações críticas no fluxo principal.
- **RNF2 — Testabilidade:** arquitetura com separação de rotas/validação/repositório; suporte a `TestClient`, mocks (`mocker.patch`/override) e dados sintéticos (`Faker("pt_BR")`).
- **RNF3 — Qualidade:** testes de integração (AAA, markers), E2E (Playwright, POM, seletores semânticos), acessibilidade (Axe + teclado) e carga (Locust).
- **RNF4 — Manutenibilidade:** Python 3.12+, tipagem/validação com Pydantic, dependências gerenciadas por `uv`/`pyproject.toml`.
- **RNF5 — Desempenho (carga):** o módulo deve suportar execução de cenários de carga Locust simulando acessos concorrentes aos fluxos de UI e API, sem erros funcionais no escopo do teste.

## 8. Critérios de aceite (alto nível)
- Formulário acessível permite cadastro válido e mostra confirmação.
- Entradas inválidas geram feedback (UI) e 422 (API).
- Suíte de testes executável por markers (`integration`, `e2e`, `accessibility`) e `locustfile.py` presente.
