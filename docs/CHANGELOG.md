## [1.5.1](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.5.0...v1.5.1) (2026-12-09)

### Correcoes de Bug

* **ci:** validar o título do PR antes da integração ([#2](https://github.com/victorh-silveira/insta-follow-manager/issues/2)) ([14f0a68](https://github.com/victorh-silveira/insta-follow-manager/commit/14f0a68ed385717ca1d38739e1d31fb27e79e1d3))
* **repo:** alinhar harness e gates de qualidade ([47b609a](https://github.com/victorh-silveira/insta-follow-manager/commit/47b609a75f8707e6fdd796cbcd56c49c7c528124))
* **repo:** usar ambiente do backend no CI ([d41746b](https://github.com/victorh-silveira/insta-follow-manager/commit/d41746bc9463ffe3cd2086f4f1c42c563cf2df77))

### Refatoracoes Tecnicas

* **repo:** consolidar arquitetura hexagonal, testes, infra e harness ([db34deb](https://github.com/victorh-silveira/insta-follow-manager/commit/db34deb32205616518384e61bc0fe10f600bfc04))

### Documentacao

* **repo:** padroniza badges do readme no estilo for-the-badge ([dda4715](https://github.com/victorh-silveira/insta-follow-manager/commit/dda47159405dde5aec7cdbda760b169eb7da0285))

## [1.5.0](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.4.0...v1.5.0) (2026-11-21)

### Funcionalidades

* **all:** implementa dark mode, dashboard analitico e nova escala visual ([19d7dae](https://github.com/victorh-silveira/insta-follow-manager/commit/19d7dae641e41160956a6a5c1b42a61847b3fadb))

## [1.4.0](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.3.0...v1.4.0) (2026-11-18)

### Funcionalidades

* **all:** suporta challenge, sessionid e acesso via rede local ([a265432](https://github.com/victorh-silveira/insta-follow-manager/commit/a265432c19187caf85029c53057deb3d0b4f570b))

## [1.3.0](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.2.1...v1.3.0) (2026-11-18)

### Funcionalidades

* **all:** adiciona aba nao sigo de volta e unfollow mutuo ([ab3e22f](https://github.com/victorh-silveira/insta-follow-manager/commit/ab3e22f45ddc394c0d457d907aecee200d3ea6ab))

## [1.2.1](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.2.0...v1.2.1) (2026-11-18)

### Correcoes de Bug

* **backend:** combina v1 e private_gql sem cache ao sincronizar seguidores ([49274d5](https://github.com/victorh-silveira/insta-follow-manager/commit/49274d5112ab637097c8960ee478a62f86e9d456))

### Documentacao

* **infra:** adicionar README em infra para descolapsar subpasta ([31f1fcb](https://github.com/victorh-silveira/insta-follow-manager/commit/31f1fcbffdda2b09f647ee6387a8b1c85c422d9e))

## [1.2.0](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.1.1...v1.2.0) (2026-11-18)

### Funcionalidades

* **all:** implementa remocao de seguidores na api e frontend ([e3d5e41](https://github.com/victorh-silveira/insta-follow-manager/commit/e3d5e41741f253961b02b40752bbebace90596aa))
* **frontend:** adiciona paleta de cores e melhorias de ui/ux ([f5a4a8c](https://github.com/victorh-silveira/insta-follow-manager/commit/f5a4a8c15ece4e5fceafdfcf01355a8b44a5a1d1))

## [1.2.0](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.1.1...v1.2.0) (2026-11-18)

### Funcionalidades

* **frontend:** adiciona paleta de cores e melhorias de ui/ux ([f5a4a8c](https://github.com/victorh-silveira/insta-follow-manager/commit/f5a4a8c15ece4e5fceafdfcf01355a8b44a5a1d1))

## [1.2.0](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.1.1...v1.2.0) (2026-11-17)

### Funcionalidades

* **frontend:** adiciona paleta de cores e melhorias de ui/ux ([f5a4a8c](https://github.com/victorh-silveira/insta-follow-manager/commit/f5a4a8c15ece4e5fceafdfcf01355a8b44a5a1d1))

## [1.1.1](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.1.0...v1.1.1) (2026-11-17)

### Correcoes de Bug

* **all:** eliminar warnings de tini, starlette e actions node20 ([7695003](https://github.com/victorh-silveira/insta-follow-manager/commit/7695003af34583958bc7e39e4f34057306b6a811))

## [1.1.0](https://github.com/victorh-silveira/insta-follow-manager/compare/v1.0.0...v1.1.0) (2026-11-17)

### Funcionalidades

* **all:** integra autenticacao e sincronizacao real com API do Instagram ([60ff7d9](https://github.com/victorh-silveira/insta-follow-manager/commit/60ff7d99dd376b0474028f5ce68c6f89ab1b5b4e))

## 1.0.0 (2026-11-17)

### Funcionalidades

* **all:** estrutura inicial do gerenciador de seguidores com DDD, Docker e CI ([36e5207](https://github.com/victorh-silveira/insta-follow-manager/commit/36e52076527ec6dddc1ee579e553cfb748bb5d71))

### Correcoes de Bug

* **ci:** audita apenas dependencias de producao no Next.js Seguranca ([42647a3](https://github.com/victorh-silveira/insta-follow-manager/commit/42647a3e402d55990707b308a534e0a52efdc0e1))
* **ci:** corrige escopo do gitleaks e elimina interpolacao SQL no repositorio ([d360094](https://github.com/victorh-silveira/insta-follow-manager/commit/d36009429101f295bd2d03c8c01a5a7fe33b67d0))
* **ci:** corrige TypeScript Validate e Hadolint nos Dockerfiles ([33b8539](https://github.com/victorh-silveira/insta-follow-manager/commit/33b8539dd840692cf78438eb74031f0873e1d0cc))
* **scripts:** adiciona suporte a venv isolada no WSL ([3724bfd](https://github.com/victorh-silveira/insta-follow-manager/commit/3724bfd4934e90ea47c7629781caabc2b58a06d6))
* **scripts:** resolve python por SO e usa caminhos relativos no YAML lint ([b0064b6](https://github.com/victorh-silveira/insta-follow-manager/commit/b0064b6bbdb84869aae15d622b834ca439054b87))

### Refatoracoes Tecnicas

* **ci:** desdobra gates por tecnologia em clean_workspace, pre-commit e CI ([6e559ae](https://github.com/victorh-silveira/insta-follow-manager/commit/6e559ae50193dfb766ef58ce955ccd2a3152ff81))

### Documentacao

* **repo:** adiciona badges seniores e aprimora arquivos markdown ([eccbfc4](https://github.com/victorh-silveira/insta-follow-manager/commit/eccbfc40ee12d5361c89323c887acab6de3e2654))
* **repo:** corrige visualizacao de pastas colapsadas no GitHub ([a3244fc](https://github.com/victorh-silveira/insta-follow-manager/commit/a3244fc3f7dfa3266c91c3458f51f1422988837b))

## 1.0.0 (2026-11-17)

### Funcionalidades

* **all:** estrutura inicial do gerenciador de seguidores com DDD, Docker e CI ([36e5207](https://github.com/victorh-silveira/insta-follow-manager/commit/36e52076527ec6dddc1ee579e553cfb748bb5d71))

### Correcoes de Bug

* **ci:** audita apenas dependencias de producao no Next.js Seguranca ([42647a3](https://github.com/victorh-silveira/insta-follow-manager/commit/42647a3e402d55990707b308a534e0a52efdc0e1))
* **ci:** corrige escopo do gitleaks e elimina interpolacao SQL no repositorio ([d360094](https://github.com/victorh-silveira/insta-follow-manager/commit/d36009429101f295bd2d03c8c01a5a7fe33b67d0))
* **ci:** corrige TypeScript Validate e Hadolint nos Dockerfiles ([33b8539](https://github.com/victorh-silveira/insta-follow-manager/commit/33b8539dd840692cf78438eb74031f0873e1d0cc))
* **scripts:** adiciona suporte a venv isolada no WSL ([3724bfd](https://github.com/victorh-silveira/insta-follow-manager/commit/3724bfd4934e90ea47c7629781caabc2b58a06d6))
* **scripts:** resolve python por SO e usa caminhos relativos no YAML lint ([b0064b6](https://github.com/victorh-silveira/insta-follow-manager/commit/b0064b6bbdb84869aae15d622b834ca439054b87))

### Refatoracoes Tecnicas

* **ci:** desdobra gates por tecnologia em clean_workspace, pre-commit e CI ([6e559ae](https://github.com/victorh-silveira/insta-follow-manager/commit/6e559ae50193dfb766ef58ce955ccd2a3152ff81))

### Documentacao

* **repo:** adiciona badges seniores e aprimora arquivos markdown ([eccbfc4](https://github.com/victorh-silveira/insta-follow-manager/commit/eccbfc40ee12d5361c89323c887acab6de3e2654))
* **repo:** corrige visualizacao de pastas colapsadas no GitHub ([a3244fc](https://github.com/victorh-silveira/insta-follow-manager/commit/a3244fc3f7dfa3266c91c3458f51f1422988837b))

# Changelog

## [1.0.0] - 2026-11-17

### Adicionado
- Backend Python (`venv`) com FastAPI, SQLite e arquitetura DDD / Clean Architecture / SOLID / TDD.
- Frontend React + Next.js + Tailwind CSS com selecao alfabetica (`A-Z`, `0-9`, `Caracteres Especiais`) por nome de exibicao e botao Unfollow.
- Dockerfiles multi-stage (`non-root`, `tini`, `standalone`) e `docker-compose.yml` com healthchecks e volumes nomeados.
- Padronizacao completa de repositorio: `AGENTS.md`, `.agents/`, `linters/commitlint.config.mjs`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `Makefile` e `docs/`.
