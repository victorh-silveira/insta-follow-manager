# ==============================================================================
#                  INSTA FOLLOW MANAGER - CORE MATRIX MAKEFILE
# ==============================================================================

SHELL := /bin/bash
PROJECT_TITLE := INSTA FOLLOW MANAGER
APP_DIR := backend

PYTHON ?= $(or $(wildcard backend/.venv-wsl/bin/python backend/.venv/bin/python),python)
CI_PYTHON ?= $(PYTHON)
CI_WORKSPACE = $(CI_PYTHON) scripts/operations/clean_workspace.py

QUALITY_PYPROJECT := backend/pyproject.toml
QUALITY_PYTHON_PIN := .python-version
QUALITY_CLEAN_AREA := all
QUALITY_GATE_TARGETS := \
	gate-python-lint gate-python-validate gate-python-security gate-python-test gate-python-build \
	gate-typescript-lint gate-typescript-validate gate-typescript-security gate-typescript-test gate-typescript-build \
	gate-react-lint gate-react-validate gate-react-security gate-react-test gate-react-build \
	gate-nextjs-lint gate-nextjs-validate gate-nextjs-security gate-nextjs-test gate-nextjs-build \
	gate-tailwind-lint gate-tailwind-validate gate-tailwind-security gate-tailwind-test gate-tailwind-build \
	gate-docker-lint gate-docker-validate gate-docker-security gate-docker-test gate-docker-build \
	gate-shell-lint gate-shell-validate gate-shell-security gate-shell-test gate-shell-build \
	gate-json-lint gate-json-validate gate-json-security gate-json-test gate-json-build \
	gate-yaml-lint gate-yaml-validate gate-yaml-security gate-yaml-test gate-yaml-build \
	gate-github-lint gate-github-validate gate-github-security gate-github-test gate-github-build \
	gate-scripts-lint gate-scripts-validate gate-scripts-security gate-scripts-test gate-scripts-build \
	gate-workflows-lint

DOCKER_DIR := infra/docker
DOCKER_COMPOSE := docker compose -f $(DOCKER_DIR)/docker-compose.yml
DOCKER_LOGS_TAIL ?= 200
DOCKER_SERVICE ?=
F ?= 1

GREEN  := \033[1;32m
YELLOW := \033[1;33m
BLUE   := \033[1;34m
CYAN   := \033[1;36m
RED    := \033[1;31m
RESET  := \033[0m

.DEFAULT_GOAL := help

.PHONY: help app-install app-run app-lint app-validate app-security app-test app-build app-clean \
        app-setup app-pre-commit app-pre-commit-run \
        install run lint validate security test build clean pre-commit \
        docker-up docker-down docker-restart docker-build docker-rebuild docker-reset docker-clean \
        docker-ps docker-logs docker-stats docker-smoke docker-shell docker-debug-up docker-debug-down \
        ci-local ci-quality ci-commitlint ci-python ci-typescript ci-react ci-nextjs ci-tailwind \
        ci-docker ci-shell ci-scripts ci-json ci-yaml ci-github ci-workflows $(QUALITY_GATE_TARGETS)

help:
	@printf '$(BLUE)========================================================================$(RESET)\n'
	@printf '$(GREEN)  $(PROJECT_TITLE) - MENU DE AJUDA$(RESET)\n'
	@printf '$(BLUE)========================================================================$(RESET)\n'
	@printf 'Uso: $(CYAN)make <comando>$(RESET)\n'
	@printf '\n$(YELLOW)App:$(RESET)\n'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-install' 'Cria backend/.venv e instala dependencias Python/Node'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-run' 'Sobe a stack local via Docker Compose'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-setup' 'Instala dependencias e configura hooks Git'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-clean' 'Limpa caches e artefatos locais'
	@printf '\n$(YELLOW)Qualidade & CI/CD (9 Tecnologias):$(RESET)\n'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-lint' 'Lint de Python, TS, React, Next, Tailwind, Docker, Shell, JSON, YAML'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-validate' 'Validate de todas as 9 tecnologias da stack'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-security' 'Seguranca de todas as 9 tecnologias da stack'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-test' 'Testes de todas as 9 tecnologias da stack'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-build' 'Build de todas as 9 tecnologias da stack'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-pre-commit' 'Instala githooks pre-commit e commit-msg'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'app-pre-commit-run' 'Roda todos os hooks por tecnologia'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'ci-quality' 'Executa os gates tecnicos do pre-commit e do CI'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'ci-local' 'Executa todos os gates exigidos pelo CI'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'clean-workspace' 'Executa uma etapa (ex: AREA=python STAGE=test)'
	@printf '\n$(YELLOW)Docker:$(RESET)\n'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-up' 'Sobe backend e frontend (build + detach)'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-down' 'Para os containers preservando o volume SQLite'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-restart' 'Reinicia os containers preservando dados'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-build' 'Builda imagens multi-stage (DOCKER_SERVICE=...)'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-rebuild' 'Rebuild sem cache e recria containers'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-ps' 'Exibe status e healthcheck dos containers'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-logs' 'Exibe logs (DOCKER_SERVICE=... DOCKER_LOGS_TAIL=200 F=1)'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-stats' 'Exibe consumo de CPU e memoria dos containers'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-smoke' 'Verifica healthcheck HTTP de backend e frontend'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-shell' 'Abre shell no container (padrao: backend)'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-debug-up' 'Sobe stack com profile debug (Dozzle em :8888)'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-debug-down' 'Para stack incluindo profile debug'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-reset' 'DESTRUTIVO - remove volumes, rebuilda e sobe do zero'
	@printf '  $(GREEN)%-24s$(RESET) %s\n' 'docker-clean' 'DESTRUTIVO - remove containers, redes, volumes e imagens'
	@printf '$(BLUE)========================================================================$(RESET)\n'

# ------------------------------------------------------------------------------
# App & Hooks
# ------------------------------------------------------------------------------
app-install:
	cd backend && $(PYTHON) -m venv .venv && ./.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
	cd frontend && npm ci

app-run: docker-up

app-setup: app-install app-pre-commit

app-pre-commit:
	bash linters/git-hooks/install.sh

app-pre-commit-run:
	pre-commit run --all-files

# Aliases de Compatibilidade
install: app-install
run: app-run
lint: app-lint
validate: app-validate
security: app-security
test: app-test
build: app-build
clean: app-clean
pre-commit: app-pre-commit

# ------------------------------------------------------------------------------
# Docker
# ------------------------------------------------------------------------------
docker-up:
	$(DOCKER_COMPOSE) up -d --build

docker-down:
	$(DOCKER_COMPOSE) down

docker-restart:
	$(DOCKER_COMPOSE) restart $(DOCKER_SERVICE)

docker-build:
	$(DOCKER_COMPOSE) build $(DOCKER_SERVICE)

docker-rebuild:
	$(DOCKER_COMPOSE) build --no-cache $(DOCKER_SERVICE)
	$(DOCKER_COMPOSE) up -d --force-recreate $(DOCKER_SERVICE)

docker-reset:
	$(DOCKER_COMPOSE) down -v --remove-orphans
	$(DOCKER_COMPOSE) up -d --build --force-recreate

docker-clean:
	$(DOCKER_COMPOSE) down -v --rmi local --remove-orphans

docker-ps:
	$(DOCKER_COMPOSE) ps -a

docker-logs:
	$(DOCKER_COMPOSE) logs $(if $(filter 1,$(F)),-f,) --tail=$(DOCKER_LOGS_TAIL) $(DOCKER_SERVICE)

docker-stats:
	docker stats --no-stream insta-manager-backend insta-manager-frontend

docker-smoke:
	@echo -e "$(CYAN)Verificando saude dos containers...$(RESET)"
	@curl -fsS http://127.0.0.1:8000/api/health && echo ""
	@curl -fsS -o /dev/null -w "Frontend HTTP %{http_code}\n" http://127.0.0.1:3000

docker-shell:
	$(DOCKER_COMPOSE) exec $(or $(DOCKER_SERVICE),backend) /bin/sh

docker-debug-up:
	$(DOCKER_COMPOSE) --profile debug up -d --build

docker-debug-down:
	$(DOCKER_COMPOSE) --profile debug down

# ------------------------------------------------------------------------------
# Quality Matrix & CI Gates
# ------------------------------------------------------------------------------
include linters/quality.mk

$(filter gate-python-%,$(QUALITY_GATE_TARGETS)): export INSTA_GATE_PYTHON = $(CI_PYTHON)

COMMITLINT = npx --yes -p @commitlint/cli -p @commitlint/config-conventional commitlint --config linters/commitlint.config.mjs

ci-commitlint:
	@set -eo pipefail; if [[ "$$COMMITLINT_PR_TITLE" == 1 ]]; then \
		IFS= read -r title; \
		message=$$(mktemp .commitlint-pr-XXXXXX); \
		trap 'rm -f -- "$$message"' EXIT; \
		printf '%s\n\n%s\n' "$$title" "Validação do assunto do pull request." > "$$message"; \
		$(COMMITLINT) --edit "$$message"; \
	elif [[ "$$COMMITLINT_STDIN" == 1 ]]; then \
		$(COMMITLINT) --verbose; \
	elif [[ -n "$$COMMIT_BASE" ]]; then \
		$(COMMITLINT) --from "$$COMMIT_BASE" --to HEAD --verbose; \
	else \
		$(COMMITLINT) --last --verbose; \
	fi

ci-python: quality-parity
	+@set -e; for gate in gate-python-lint gate-python-validate gate-python-security gate-python-test gate-python-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-typescript:
	+@set -e; for gate in gate-typescript-lint gate-typescript-validate gate-typescript-security gate-typescript-test gate-typescript-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-react:
	+@set -e; for gate in gate-react-lint gate-react-validate gate-react-security gate-react-test gate-react-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-nextjs:
	+@set -e; for gate in gate-nextjs-lint gate-nextjs-validate gate-nextjs-security gate-nextjs-test gate-nextjs-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-tailwind:
	+@set -e; for gate in gate-tailwind-lint gate-tailwind-validate gate-tailwind-security gate-tailwind-test gate-tailwind-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-docker:
	+@set -e; for gate in gate-docker-lint gate-docker-validate gate-docker-security gate-docker-test gate-docker-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-shell:
	+@set -e; for gate in gate-shell-lint gate-shell-validate gate-shell-security gate-shell-test gate-shell-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-json:
	+@set -e; for gate in gate-json-lint gate-json-validate gate-json-security gate-json-test gate-json-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-yaml:
	+@set -e; for gate in gate-yaml-lint gate-yaml-validate gate-yaml-security gate-yaml-test gate-yaml-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-workflows:
	+@set -e; for gate in gate-workflows-lint; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

gate-python-lint: quality-python-version
	$(CI_WORKSPACE) --area python --stage lint

gate-python-validate: quality-python-version
	$(CI_WORKSPACE) --area python --stage validate

gate-python-security: quality-python-version
	$(CI_WORKSPACE) --area python --stage security

gate-python-test: quality-python-version
	$(CI_WORKSPACE) --area python --stage test --coverage-fail-under 100

gate-python-build: quality-python-version
	$(CI_WORKSPACE) --area python --stage build

gate-typescript-lint:
	$(CI_WORKSPACE) --area typescript --stage lint

gate-typescript-validate:
	$(CI_WORKSPACE) --area typescript --stage validate

gate-typescript-security:
	$(CI_WORKSPACE) --area typescript --stage security

gate-typescript-test:
	$(CI_WORKSPACE) --area typescript --stage test

gate-typescript-build:
	$(CI_WORKSPACE) --area typescript --stage build

gate-react-lint:
	$(CI_WORKSPACE) --area react --stage lint

gate-react-validate:
	$(CI_WORKSPACE) --area react --stage validate

gate-react-security:
	$(CI_WORKSPACE) --area react --stage security

gate-react-test:
	$(CI_WORKSPACE) --area react --stage test

gate-react-build:
	$(CI_WORKSPACE) --area react --stage build

gate-nextjs-lint:
	$(CI_WORKSPACE) --area nextjs --stage lint

gate-nextjs-validate:
	$(CI_WORKSPACE) --area nextjs --stage validate

gate-nextjs-security:
	$(CI_WORKSPACE) --area nextjs --stage security

gate-nextjs-test:
	$(CI_WORKSPACE) --area nextjs --stage test

gate-nextjs-build:
	$(CI_WORKSPACE) --area nextjs --stage build

gate-tailwind-lint:
	$(CI_WORKSPACE) --area tailwind --stage lint

gate-tailwind-validate:
	$(CI_WORKSPACE) --area tailwind --stage validate

gate-tailwind-security:
	$(CI_WORKSPACE) --area tailwind --stage security

gate-tailwind-test:
	$(CI_WORKSPACE) --area tailwind --stage test

gate-tailwind-build:
	$(CI_WORKSPACE) --area tailwind --stage build

gate-docker-lint:
	$(CI_WORKSPACE) --area docker --stage lint

gate-docker-validate:
	$(CI_WORKSPACE) --area docker --stage validate

gate-docker-security:
	$(CI_WORKSPACE) --area docker --stage security

gate-docker-test:
	$(CI_WORKSPACE) --area docker --stage test

gate-docker-build:
	$(CI_WORKSPACE) --area docker --stage build

gate-shell-lint:
	$(CI_WORKSPACE) --area shell --stage lint

gate-shell-validate:
	$(CI_WORKSPACE) --area shell --stage validate

gate-shell-security:
	$(CI_WORKSPACE) --area shell --stage security

gate-shell-test:
	$(CI_WORKSPACE) --area shell --stage test

gate-shell-build:
	$(CI_WORKSPACE) --area shell --stage build

gate-json-lint:
	$(CI_WORKSPACE) --area json --stage lint

gate-json-validate:
	$(CI_WORKSPACE) --area json --stage validate

gate-json-security:
	$(CI_WORKSPACE) --area json --stage security

gate-json-test:
	$(CI_WORKSPACE) --area json --stage test

gate-json-build:
	$(CI_WORKSPACE) --area json --stage build

gate-yaml-lint:
	$(CI_WORKSPACE) --area yaml --stage lint

gate-yaml-validate:
	$(CI_WORKSPACE) --area yaml --stage validate

gate-yaml-security:
	$(CI_WORKSPACE) --area yaml --stage security

gate-yaml-test:
	$(CI_WORKSPACE) --area yaml --stage test

gate-yaml-build:
	$(CI_WORKSPACE) --area yaml --stage build

gate-workflows-lint:
	$(CI_WORKSPACE) --area workflows --stage lint

gate-github-lint:
	$(CI_WORKSPACE) --area github --stage lint

gate-github-validate:
	$(CI_WORKSPACE) --area github --stage validate

gate-github-security:
	$(CI_WORKSPACE) --area github --stage security

gate-github-test:
	$(CI_WORKSPACE) --area github --stage test

gate-github-build:
	$(CI_WORKSPACE) --area github --stage build

gate-scripts-lint:
	$(CI_WORKSPACE) --area scripts --stage lint

gate-scripts-validate:
	$(CI_WORKSPACE) --area scripts --stage validate

gate-scripts-security:
	$(CI_WORKSPACE) --area scripts --stage security

gate-scripts-test:
	$(CI_WORKSPACE) --area scripts --stage test

gate-scripts-build:
	$(CI_WORKSPACE) --area scripts --stage build

ci-github:
	+@set -e; for gate in gate-github-lint gate-github-validate gate-github-security gate-github-test gate-github-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-scripts:
	+@set -e; for gate in gate-scripts-lint gate-scripts-validate gate-scripts-security gate-scripts-test gate-scripts-build; do \
		$(MAKE) --no-print-directory "$$gate"; \
	done

ci-local: ci-commitlint ci-python ci-typescript ci-react ci-nextjs ci-tailwind ci-docker ci-shell ci-json ci-yaml ci-workflows
ci-quality: ci-python ci-typescript ci-react ci-nextjs ci-tailwind ci-docker ci-shell ci-json ci-yaml ci-workflows
