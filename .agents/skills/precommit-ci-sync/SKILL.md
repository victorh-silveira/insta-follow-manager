---
name: precommit-ci-sync
description: Garante paridade bidirecional entre pre-commit, Makefile e GitHub Actions CI.
---

# Pre-Commit & CI Bidirectional Sync — Insta Follow Manager

Habilidade operacional obrigatoria para criacao, alteracao e auditoria de verificacoes de qualidade, lint, build e testes no repositorio **Insta Follow Manager**. Garante sincronizacao bidirecional estrita entre `.pre-commit-config.yaml`, `Makefile` e `.github/workflows/ci.yml`, centralizando toda a logica de execucao em `scripts/operations/clean_workspace.py`, em conformidade com `AGENTS.md`, `docs/engineering-standards.md` e `.agents/rules/insta-engineering.mdc`.

---

## 1. Identidade, Autoridade e Principios

- **SSOT de Verificacao (`clean_workspace.py`):** Toda regra de validacao, lint, build ou teste executada no ciclo de desenvolvimento ou integracao continua deve ser implementada exclusivamente em `scripts/operations/clean_workspace.py`.
- **Paridade Bidirecional Estrita:** `.pre-commit-config.yaml`, `Makefile` e `.github/workflows/ci.yml` atuam apenas como orquestradores finos que invocam os mesmos alvos de `scripts/operations/clean_workspace.py`, eliminando divergencias entre maquina local e CI.
- **Taxonomia Deterministica (`<Tecnologia> | <Etapa>`):** Todos os hooks no `.pre-commit-config.yaml` e steps no `.github/workflows/ci.yml` devem identificar explicitamente a tecnologia especifica e a etapa executada, proibindo rotulos genericos ou opacos.
- **Higiene de Codigo e Visual:** Zero comentarios (`#`) em `scripts/operations/clean_workspace.py` (salvo shebang `#!/...` ou `# type: ignore[...]`), **PT-BR** obrigatorio em documentacao e commits, e **zero emojis** em qualquer artefato.

---

## 2. Hard Gates de Sincronizacao (Inviolaveis)

Nenhuma alteracao em hooks, alvos de Make, pipelines de CI ou scripts de validacao pode ser aprovada se violar qualquer gate abaixo:

| Gate | Regra Estrita |
| :--- | :--- |
| **Implementacao Centralizada** | Toda verificacao deve ser implementada em `scripts/operations/clean_workspace.py`, nunca duplicada em scripts inline no YAML do CI ou no `Makefile`. |
| **Paridade Tripla** | Qualquer adicao, alteracao ou remocao de check deve ser refletida simultaneamente em `.pre-commit-config.yaml`, `Makefile` e `.github/workflows/ci.yml`. |
| **Nomenclatura Canonica** | Todos os hooks e steps devem seguir estritamente o padrao `<Tecnologia> | <Etapa>` com tecnologia especifica. |
| **Validacao Local Obrigatoria** | Toda alteracao deve ser validada localmente via `python scripts/operations/clean_workspace.py --area <area> --stage <stage>` antes de concluir a tarefa. |
| **Zero Comentarios em Scripts** | 100% proibido escrever comentarios explicativos (`#`) em `scripts/operations/clean_workspace.py` e demais arquivos em `scripts/`. |
| **Sincronizacao Documental** | Mudancas no fluxo de validacao ou etapas do pipeline exigem atualizacao de `docs/engineering-standards.md` e `AGENTS.md`. |

---

## 3. Arquitetura de Paridade Bidirecional

```text
.pre-commit-config.yaml  <--->  Makefile  <--->  .github/workflows/ci.yml
           \                        |                        /
            \                       v                       /
             +--->  scripts/operations/clean_workspace.py  <+
                          (--area <area> --stage <stage>)
```

| Superficie | Responsabilidade Estrita | Contrato de Integracao |
| :--- | :--- | :--- |
| **`scripts/operations/clean_workspace.py`** | Implementa de forma deterministica cada etapa de validacao por `--area` e `--stage`, garantindo limpeza de residuos e codigo de saida fiel. | Fonte unica de verdade para execucao de lint, validacao, build e testes. |
| **`.pre-commit-config.yaml`** | Executa os gates locais antes do commit, bloqueando regressao antes que chegue ao historico Git. | Invoca `scripts/operations/clean_workspace.py` com nomes de hook no formato `<Tecnologia> | <Etapa>`. |
| **`Makefile`** | Fornece interface padronizada de linha de comando para desenvolvedores rodarem verificacoes por area ou etapa. | Delega diretamente para `python scripts/operations/clean_workspace.py --area <area> --stage <stage>`. |
| **`.github/workflows/ci.yml`** | Executa a verificacao remota completa em pull requests e pushes no GitHub Actions. | Espelha os mesmos steps `<Tecnologia> | <Etapa>` e invocacoes de `scripts/operations/clean_workspace.py`. |

---

## 4. Taxonomia Obrigatoria de Hooks e Steps (`<Tecnologia> | <Etapa>`)

Todos os hooks em `.pre-commit-config.yaml` e steps em `.github/workflows/ci.yml` devem nomear a tecnologia especifica e a etapa no formato `<Tecnologia> | <Etapa>`:

| Padrao Canonico | Exemplo Obrigatorio | Proibido (Generico / Fora do Padrao) |
| :--- | :--- | :--- |
| `<Tecnologia> | <Etapa>` | `Python | Lint` | `Lint backend`, `Run flake8/ruff`, `Check python` |
| `<Tecnologia> | <Etapa>` | `TypeScript | Validate` | `Typecheck`, `TS check`, `Validate frontend types` |
| `<Tecnologia> | <Etapa>` | `React (ESLint) | Lint` | `ESLint`, `Frontend lint`, `Lint UI` |
| `<Tecnologia> | <Etapa>` | `Tailwind CSS | Validate` | `Check CSS`, `Tailwind check`, `Style validation` |
| `<Tecnologia> | <Etapa>` | `Next.js | Build` | `Build frontend`, `Next build`, `Compile app` |
| `<Tecnologia> | <Etapa>` | `Docker | Lint` | `Hadolint`, `Check Dockerfile`, `Container lint` |
| `<Tecnologia> | <Etapa>` | `Shell | Lint` | `Shellcheck`, `Lint scripts`, `Check bash` |

---

## 5. Anti-Padroes Bloqueados em Revisao

Rejeite imediatamente qualquer entrega que apresente:

1. Logica de verificacao, comandos encadeados ou scripts shell embutidos diretamente em `.github/workflows/ci.yml`, `.pre-commit-config.yaml` ou `Makefile` fora de `scripts/operations/clean_workspace.py`.
2. Check adicionado apenas no CI ou apenas no pre-commit, quebrando a paridade bidirecional.
3. Nomes de hooks ou steps que omitam a tecnologia especifica ou nao sigam `<Tecnologia> | <Etapa>` (ex.: `Backend Tests`, `Lint All`, `Build`).
4. Tarefa encerrada sem execucao local bem-sucedida de `python scripts/operations/clean_workspace.py --area <area> --stage <stage>`.
5. Comentarios explicativos (`#`) adicionados dentro de `scripts/operations/clean_workspace.py`.

---

## 6. Protocolo de Execucao (Definition of Done)

Ao criar, modificar ou remover qualquer check de qualidade, lint, build ou teste, execute na ordem:

1. **Implementacao no SSOT:** Adicione ou atualize a verificacao em `scripts/operations/clean_workspace.py` sob `--area <area>` e `--stage <stage>`, mantendo funcoes pequenas, responsabilidade unica e zero comentarios (`#`).
2. **Sincronizacao Bidirecional:** Atualize simultaneamente `.pre-commit-config.yaml`, `Makefile` e `.github/workflows/ci.yml` invocando `python scripts/operations/clean_workspace.py --area <area> --stage <stage>`.
3. **Padronizacao de Nomes:** Verifique se todos os hooks e steps afetados utilizam exatamente o formato `<Tecnologia> | <Etapa>` com a tecnologia especifica.
4. **Execucao Local:** Rode `python scripts/operations/clean_workspace.py --area <area> --stage <stage>` localmente e confirme saida limpa e codigo de retorno `0`.
5. **Sincronizacao e Commit:** Atualize `docs/engineering-standards.md` se houver mudanca na matriz de checks e finalize com Conventional Commit em PT-BR validado por `linters/commitlint.config.mjs`.

### Ferramentas obrigatórias de validação

O alvo `workflows/lint` executa o actionlint no pre-commit, no `make app-lint` e no CI.
Instale `actionlint` e `gitleaks` no PATH. O lint de Python usa Ruff no ambiente do backend.
A etapa de segurança exige Gitleaks e Bandit e falha quando uma ferramenta obrigatória está indisponível.
