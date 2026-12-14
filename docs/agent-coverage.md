# Cobertura do harness

## Perfis de engenharia

O [catálogo em AGENTS.md](../AGENTS.md#perfis-e-fluxo-de-trabalho) relaciona responsabilidades e stacks locais. A [regra comum](../.agents/rules/engenharia-senior.mdc) e a [regra de testes](../.agents/rules/insta-testing.mdc) orientam a verificação por camada.

O [CI/CD-Senior](../.agents/agents/ci-cd-senior.md) verifica a paridade entre `make ci-local` e os jobs obrigatórios do GitHub Actions.

## Execução do CI local

Para executar uma única etapa do runner, use `make clean-workspace AREA=python STAGE=test`. O Makefile resolve o caminho do script no projeto.

Na raiz do projeto, execute `make ci-local` em WSL/Linux. Cada job remoto chama o mesmo alvo de área disponível no Makefile. Para reproduzir apenas o job Python, execute `make ci-python`. A variável `CI_PYTHON` permite indicar o executável do ambiente. O verificador de paridade bloqueia divergências entre o conjunto local e as dependências da publicação.

Prepare as dependências de `backend/` e `frontend/` com `make app-install`. Deixe Docker Compose, Hadolint, Trivy, ShellCheck, Yamllint, Gitleaks e actionlint disponíveis no PATH. O gate Python exige 100% de linhas e branches do backend. Para verificar o intervalo de commits de um PR contra a referência local da branch principal, use `COMMIT_BASE=origin/main make ci-commitlint`.

Os alvos `app-lint`, `app-validate`, `app-security`, `app-test` e `app-build` chamam a mesma matriz de gates que os jobs do GitHub Actions. A matriz fica no `Makefile` e o contrato comum em `linters/quality.mk`. Uma etapa isolada pode ser executada com `make clean-workspace AREA=python STAGE=test`.

O hook de pre-commit executa `make ci-quality` em todo commit. O hook de commit-msg valida a mensagem. Use `make app-clean` para limpar o workspace explicitamente.

## Skills globais por superfície

As skills vêm do catálogo global declarado em [AGENTS.md](../AGENTS.md#skills-globais-e-economia-de-tokens).

| Superfície | Regras | Skills globais |
|---|---|---|
| Domínio e casos de uso | `insta-architecture-senior.mdc`, `insta-testing.mdc` | `ddd-hexagonal-architect`, `python-pro`, `pytest-skill`, `test-driven-development` |
| Contratos HTTP e frontend | `insta-testing.mdc`, `insta-infra-docker.mdc` | `typescript-expert`, `vitest-skill`, `verification-before-completion` |
| Paridade e infraestrutura | `insta-engineering.mdc`, `insta-git-commit.mdc`, `insta-infra-docker.mdc` | `github-actions-advanced`, `docker-management`, `verification-before-completion` |
