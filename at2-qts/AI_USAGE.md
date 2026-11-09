# AI_USAGE.md — Relatório de Transparência de Uso de IA
**Disciplina:** AT2 — Qualidade e Teste de Software  
**Projeto:** Guará Vivo (módulo de registro de avistamentos) — Kunz BioTech  
**Data:** 2026-11-08

## 1. Ferramenta(s) de IA utilizada(s)
- **Assistente:** OpenCode (modelo conforme sessão: `opencode/iceman-free`), utilizado via interface de chat no ambiente de desenvolvimento do aluno.
- **Finalidade:** apoio à geração de artefatos de engenharia/QA (documentação, estrutura de projeto, código e testes) a partir dos requisitos fornecidos pelo usuário.

## 2. Escopo do apoio da IA
A IA foi utilizada para:
- Propor e gerar a estrutura de pastas do projeto.
- Gerar/atualizar `pyproject.toml` compatível com `uv` e Python 3.12+, incluindo dependências e markers de pytest.
- Gerar documentação de especificação e governança: `PRD.md`, `.cursorrules`, este `AI_USAGE.md`.
- Implementar o módulo FastAPI (`app/main.py`, modelos, repositório, dependências) e templates Jinja2 com requisitos básicos de acessibilidade.
- (Fases subsequentes, quando solicitadas) auxiliar na criação de fixtures/factories, testes de integração (pytest/TestClient/mocks/Faker), E2E (Playwright/POM/seletores semânticos), acessibilidade (Axe-core/teclado) e carga (Locust).

## 3. O que foi fornecido pelo usuário (insumo humano)
- Contexto de domínio (Guará Vivo, Kunz BioTech, Vale do Ribeira e Lagamar, *Eudocimus ruber*).
- Escopo funcional do módulo (cadastro manual: data, local, quantidade, observações).
- Stack obrigatória e requisitos estruturais das Fases 1–4.
- Solicitação explícita de execução/geração dos artefatos (“pode executar”, “sim”).

## 4. Validação e responsabilidade
- O conteúdo gerado por IA **deve ser revisado** pelo(s) autor(es) quanto a correção, adequação ao enunciado, segurança e execução local.
- A execução de comandos (`uv sync`, instalação de navegadores Playwright, execução de testes/Locust) e a conferência dos resultados são responsabilidades da equipe.
- Decisões finais de design, conformidade com a disciplina e submissão do trabalho são de responsabilidade humana.

## 5. Limitações conhecidas
- A IA pode produzir suposições de implementação (ex.: persistência em memória) que devem ser validadas contra o esperado pelo professor/rubrica.
- Dependências/versões e comportamento de ferramentas (Axe/Playwright/Locust) podem variar por ambiente; recomenda-se validar com os comandos documentados no `README.md`.
- Acessibilidade automatizada (Axe) **não substitui** testes manuais completos, mas complementa a verificação.

## 6. Declaração de integridade
Este relatório descreve de forma transparente o uso de IA como ferramenta de apoio. O trabalho final deve refletir a compreensão e validação do(s) estudante(s) sobre os artefatos entregues.
