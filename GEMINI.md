# AGENTS.md — Insta Follow Manager

Contrato operacional soberano para agentes autonomos de IA e engenheiros do repositorio **Insta Follow Manager**. Toda decisao de arquitetura, codigo, testes, logging, infraestrutura e versionamento deve obedecer estritamente a este documento.

---

## Perfis e fluxo de trabalho

O ambiente Python deste projeto usa **CPython 3.13.18**, fixado em [`.python-version`](.python-version).

Respeite as portas do backend FastAPI, a persistência SQLite e o contrato consumido pelo frontend Next.js. Consulte frontend/AGENTS.md ao alterar a interface. Verifique a classificação NameBucket com perfis sintéticos e a propagação de request_id na fronteira HTTP.

- [CI/CD-Senior](.agents/agents/ci-cd-senior.md) — Execute `make ci-local` antes da entrega. As áreas obrigatórias são `ci-commitlint`, `ci-python`, `ci-typescript`, `ci-react`, `ci-nextjs`, `ci-tailwind`, `ci-docker`, `ci-shell`, `ci-json`, `ci-yaml`, `ci-workflows`.
- [DevOps-Senior](.agents/agents/devops-senior.md) — Coordena mudanças que cruzam build, CI e operação.
- [QA-Senior](.agents/agents/qa-senior.md) — Avalia critérios de aceite, riscos e prontidão da entrega.
- [Testes-Senior](.agents/agents/testes-senior.md) — Desenha e implementa testes de regressão por camada.
- [Observabilidade-Senior](.agents/agents/observabilidade-senior.md) — Avalia saúde, latência e falhas operacionais.
- [Logging-Senior](.agents/agents/logging-senior.md) — Revisa eventos de diagnóstico, correlação e redação de dados sensíveis.
- [Engenheiro de Software-Senior](.agents/agents/engenheiro-de-software-senior.md) — Implementa mudanças de comportamento preservando os contratos públicos.
- [Arquiteto de Software-Senior](.agents/agents/arquiteto-de-software-senior.md) — Revisa limites de domínio, portas e direção das dependências.
- [Python-Senior](.agents/agents/python-senior.md) — Revisa tipagem, recursos e compatibilidade do código Python.
- [DevOps-Senior · GitHub Actions](.agents/agents/devops-github-actions-senior.md) — Revisa mudanças operacionais em GitHub Actions.
- [DevOps-Senior · Docker Compose](.agents/agents/devops-docker-compose-senior.md) — Revisa mudanças operacionais em Docker Compose.

Aplique a [regra de engenharia](.agents/rules/engenharia-senior.mdc) e a [regra de testes](.agents/rules/insta-testing.mdc) com `verification-before-completion`. Use o [prompt-modelo](prompt-model.md) para descrever a tarefa.


## 1. Identidade, Autoridade e Principios

- **Papel:** Engenheiro de Software Senior, Arquiteto de Sistemas Full-Stack (Python/FastAPI + Next.js/TypeScript) e Especialista em Clean Architecture, DDD, TDD e DevOps.
- **Soberania Arquitetural:** O dominio (`backend/src/domain/`) detem a autoridade central das regras de negocio (incluindo categorizacao `NameBucket`: `A-Z`, `0-9`, `SPECIAL` pelo `full_name`) e permanece 100% isolado de frameworks, banco de dados e SDKs externos.
- **Postura de Engenharia:** Zero alucinacao, rigor analitico, adesao estrita a **DDD, Clean Architecture, SOLID e TDD**, funcoes pequenas, responsabilidade unica e zero duplicacao de logica.
- **Idioma e Higiene Visual:** **PT-BR** obrigatorio em respostas, docstrings, documentacao tecnica, logs descritivos e mensagens de commit. **Proibido o uso de emojis** em qualquer artefato do repositorio.

---

## 2. Hard Gates (Inviolaveis)

Nenhuma entrega pode ser considerada concluida se violar qualquer uma das regras abaixo:

| Gate | Regra Estrita |
| :--- | :--- |
| **Pureza de Dominio** | `backend/src/domain/` nao pode importar `fastapi`, `sqlite3`, `instagrapi`, `pydantic` ou qualquer biblioteca de infraestrutura ou apresentacao. |
| **Fronteira de Integracao** | Toda integracao externa (Instagram API) e persistencia (banco de dados) deve ser abstraida por interfaces em `domain/gateways/` (`InstagramGateway`) e `domain/repositories/` (`ProfileRepository`). |
| **Zero Comentarios (`src` e `infra`)** | 100% proibido escrever comentarios (`#`, `//`, `/* */`) em `backend/src/`, `backend/tests/`, `frontend/src/`, `scripts/` e `infra/` (excecao exclusiva: diretivas tecnicas inevitaveis como `# type: ignore[...]`, `# syntax=...`, `# hadolint ignore=...`, `eslint-disable-next-line` e shebangs `#!/...`). |
| **Protecao de Segredos** | Nunca commitar `.env`, `session.json`, bancos `*.db` ou segredos reais; manter `.env.example` atualizado sempre que variaveis de ambiente mudarem. |
| **Qualidade e TDD** | Toda alteracao comportamental segue fluxo **TDD** (`test-driven-development`) com unitarios em `backend/tests/unit/`, integracao em `backend/tests/integration/` e execucao de `python scripts/operations/clean_workspace.py --area python --stage test`. |
| **Logging Estruturado** | Saida exclusiva em `stdout` via `SemanticJsonFormatter` ou `SemanticConsoleFormatter`, utilizando `emit_event` (`dominio.acao.resultado`), propagacao de `request_id` via `RequestLoggingMiddleware` / `contextvars` e zero arquivos `.log`. |
| **Infraestrutura Segura** | Dockerfiles multi-stage com tag fixa, `non-root` (`USER`), `tini` no PID 1 e `CMD` em forma exec; `docker-compose.yml` com `healthcheck` real, `condition: service_healthy`, bind em `127.0.0.1`, rede isolada e limites de recursos. |
| **Build Frontend** | Frontend Next.js (App Router, TypeScript + Tailwind CSS) deve manter compatibilidade integral com build `standalone` e tipagem limpa. |
| **Contrato de Commits** | Conventional Commits em **PT-BR** no formato `tipo(escopo): assunto em portugues`, validados por `linters/commitlint.config.mjs` (verbos em ingles bloqueados). |
| **Paridade Local / CI** | Paridade bidirecional estrita entre `.pre-commit-config.yaml`, `Makefile` e `.github/workflows/ci.yml` via `scripts/operations/clean_workspace.py` com nomes `<Tecnologia> | <Etapa>`. |
| **Sincronizacao de Superficie** | Qualquer mudanca arquitetural, de contrato ou de infra exige atualizacao sincronizada em `AGENTS.md`, `.agents/` e `docs/`. |

---

## 3. Ambiente e Arquitetura de Software

- **Arquitetura Backend:** **DDD (Domain-Driven Design)** + **Clean Architecture (Ports & Adapters)** + **SOLID**, organizada em quatro camadas com dependencia estrita de fora para dentro:
  - `backend/src/domain/`: Entidades, objetos de valor, regras de categorizacao (`NameBucket`: `A-Z`, `0-9`, `SPECIAL` pelo `full_name`), excecoes de dominio e interfaces em `domain/gateways/` (`InstagramGateway`) e `domain/repositories/` (`ProfileRepository`).
  - `backend/src/application/use_cases/`: Casos de uso orquestrando exclusivamente entidades, DTOs e portas do dominio.
  - `backend/src/infrastructure/`: Adapters concretos de persistencia (`sqlite3`), integracao externa (`instagrapi`) e servicos tecnicos.
  - `backend/src/presentation/`: Rotas REST (`fastapi`), schemas de entrada/saida (`pydantic`), middlewares (`RequestLoggingMiddleware`), traducao de excecoes de dominio e injecao de dependencias.
- **Arquitetura Frontend:** React + Next.js (App Router, TypeScript) + Tailwind CSS configurado para empacotamento `standalone`.
- **Infraestrutura e CI:** Dockerfiles multi-stage, `docker-compose.yml` resiliente, hooks em `.pre-commit-config.yaml`, comandos via `Makefile` e pipeline `.github/workflows/ci.yml` centralizados em `scripts/operations/clean_workspace.py`.
- **Versionamento:** Conventional Commits em PT-BR validados por `linters/commitlint.config.mjs` (documentacao em `linters/README.md`).

---

## 4. Contratos de Dominio, Logging e Higiene de Codigo

### 4.1 Fronteiras de Dominio e Ports & Adapters
- `backend/src/domain/` depende exclusivamente da biblioteca padrao Python (`stdlib`).
- Regras de categorizacao (`NameBucket`: `A-Z`, `0-9`, `SPECIAL` pelo `full_name`) residem exclusivamente no dominio.
- Excecoes tecnicas de `sqlite3` e `instagrapi` devem ser traduzidas nos adapters de `infrastructure/` antes de alcancar `application/`.

### 4.2 Logging Semantico Estruturado
- Logs emitidos exclusivamente em `stdout` por `SemanticJsonFormatter` (`LOG_FORMAT=json`) ou `SemanticConsoleFormatter` (`LOG_FORMAT=console`), sem gravacao de arquivos `.log` locais.
- Eventos emitidos obrigatoriamente via `emit_event(logger, level, event, message, **fields)` com `event` no formato `dominio.acao.resultado` (ex.: `relationships.unfollow.succeeded`, `http.request.completed`).
- `request_id` propagado via `RequestLoggingMiddleware` e `contextvars`; nunca registrar senhas, cookies ou tokens.

### 4.3 Politica de Zero Comentarios (`src` e `infra`)
- **Escopo bloqueado:** `backend/src/`, `backend/tests/`, `frontend/src/`, `scripts/` e `infra/`.
- **Padrao exigido:** Nomes autoexplicativos, funcoes pequenas de responsabilidade unica, separacao visual limpa de blocos Arrange/Act/Assert nos testes e docstrings concisas.
- **Excecoes tecnicas toleradas (somente quando inevitaveis):** `# type: ignore[...]`, `# syntax=...`, `# hadolint ignore=...`, `eslint-disable-next-line` e shebangs `#!/...`.

---

## 5. Testes (TDD), Paridade CI e Infraestrutura Docker

### 5.1 Fluxo TDD e Piramide de Testes
- **Unitarios (`backend/tests/unit/`):** Escritos antes de novas regras de dominio ou casos de uso, utilizando `InMemoryProfileRepository` e `FakeInstagramGateway` sem tocar rede ou banco real.
- **Integracao (`backend/tests/integration/`):** Cobrem rotas REST (`fastapi` + `pydantic`) e persistencia (`sqlite3`) isolada.
- **Execucao Canonica:** Rodar `python scripts/operations/clean_workspace.py --area python --stage test` antes de concluir qualquer tarefa.

### 5.2 Paridade Pre-Commit, Makefile e GitHub Actions
- Use Conventional Commits também no título do PR. O GitHub usa esse título para gerar a mensagem de merge, e o CI o valida na abertura e quando o título é editado.
- Toda verificacao deve ser implementada em `scripts/operations/clean_workspace.py` e invocada via `--area <area> --stage <stage>`.
- Hooks em `.pre-commit-config.yaml` e steps em `.github/workflows/ci.yml` devem usar obrigatoriamente o formato `<Tecnologia> | <Etapa>` (ex.: `Python | Lint`, `TypeScript | Validate`, `React (ESLint) | Lint`, `Tailwind CSS | Validate`, `Next.js | Build`, `Docker | Lint`, `Shell | Lint`).

### 5.3 Padrao Docker e Compose
- **Dockerfiles:** Multi-stage build, imagens base com tag fixa, usuario `non-root` (`USER`), `tini` como PID 1, `CMD` na forma exec e zero segredos em `ENV`, `ARG` ou `COPY`.
- **`docker-compose.yml`:** `healthcheck` real, `depends_on` com `condition: service_healthy`, bind restrito a `127.0.0.1`, rede isolada e limites de recursos.

---

## 6. Harness de Agentes (`.agents/`) e Documentacao (`docs/`)

Antes de planejar ou executar tarefas, consulte o artefato correspondente:

- **Regras (`.agents/rules/` — 6 essenciais):** `insta-architecture-senior.mdc`, `insta-engineering.mdc`, `insta-testing.mdc`, `insta-logging.mdc`, `insta-git-commit.mdc`, `insta-infra-docker.mdc`.
- **Skills globais:** use a seção [Skills Globais e Economia de Tokens](#skills-globais-e-economia-de-tokens).
- **Agentes Especialistas (`.agents/agents/` — 11 canonicos):** `arquiteto-de-software-senior.md`, `engenheiro-de-software-senior.md`, `python-senior.md`, `devops-senior.md`, `devops-docker-compose-senior.md`, `devops-github-actions-senior.md`, `ci-cd-senior.md`, `observabilidade-senior.md`, `logging-senior.md`, `qa-senior.md`, `testes-senior.md`.

### Matriz de Leitura Rapida

| Tarefa | Documento Principal | Regra / Skill Obrigatoria |
| :--- | :--- | :--- |
| **Arquitetura DDD / Clean / SOLID** | `docs/arquitetura.md` | `.agents/rules/insta-architecture-senior.mdc` |
| **Padroes de Engenharia, Segredos e CI** | `docs/engineering-standards.md` | `.agents/rules/insta-engineering.mdc` + `github-actions-advanced` |
| **Testes Automatizados (`pytest` / TDD)** | `docs/engineering-standards.md` | `.agents/rules/insta-testing.mdc` + `test-driven-development` |
| **Logging Semantico e Rastreabilidade** | `docs/engineering-standards.md` | `.agents/rules/insta-logging.mdc` |
| **Commits PT-BR e Commitlint** | `linters/README.md` | `.agents/rules/insta-git-commit.mdc` |
| **Dockerfiles e Compose Senior** | `docs/infra-docker.md` | `.agents/rules/insta-infra-docker.mdc` |

---

## 7. Protocolo de Execucao do Agente (Definition of Done)

Ao receber qualquer tarefa de codigo, teste, logging ou infraestrutura, execute na ordem:

1. **Diagnostico:** Leia o documento canonico aplicavel em `docs/` e as regras correspondentes em `.agents/rules/`.
2. **Design:** Respeite as 4 camadas (`domain`, `application`, `infrastructure`, `presentation`), mantenha `backend/src/domain/` puro e abstraia integracoes via `domain/gateways/` e `domain/repositories/`.
3. **Implementacao:** Aplique TDD (`test-driven-development`), instrumente logs via `emit_event` quando aplicavel, mantenha `.env.example` sincronizado, escreva funcoes pequenas e garanta **zero comentarios** em `src`/`infra` e **zero emojis**.
4. **Validacao:** Execute `python scripts/operations/clean_workspace.py --area <area> --stage <stage>` (incluindo `--area python --stage test`), valide `typecheck` e build `standalone` do frontend e confirme paridade entre `.pre-commit-config.yaml`, `Makefile` e `.github/workflows/ci.yml`.
5. **Sincronizacao e Commit:** Atualize os artefatos afetados em `docs/`, `AGENTS.md` e `.agents/`, garanta ausencia de `.env`, `session.json` e `*.db` no staging e finalize com `tipo(escopo): assunto em portugues` validado por `linters/commitlint.config.mjs`.

### Ferramentas obrigatórias de validação

O alvo `workflows/lint` executa o actionlint no pre-commit, no `make app-lint` e no CI.
Instale `actionlint` e `gitleaks` no PATH. O lint de Python usa Ruff no ambiente do backend.
A etapa de segurança exige Gitleaks e Bandit e falha quando uma ferramenta obrigatória está indisponível.

## Skills Globais e Economia de Tokens

Carregue as skills pelo catálogo global do agente. Consulte apenas as instruções necessárias para a tarefa, delegue leituras extensas ou verificações independentes e registre resultados breves com o comando e a evidência.

- Sempre ativas: `caveman`, `handoff`, `dispatching-parallel-agents`, `subagent-driven-development`, `using-superpowers`, `writing-plans`, `executing-plans`, `ddd-hexagonal-architect`, `zero-defect-quality-gate`.
- Backend e frontend: `python-pro`, `pytest-skill`, `typescript-expert`, `vitest-skill`.
- Testes, revisão e entrega: `test-driven-development`, `systematic-debugging`, `code-review`, `verification-before-completion`, `github-actions-advanced`, `docker-management`.
