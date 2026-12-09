---
name: tdd-workflow
description: Fluxo padrao de desenvolvimento orientado a testes para o backend e frontend.
---

# TDD Workflow — Insta Follow Manager

Habilidade operacional obrigatoria para desenvolvimento orientado a testes (Test-Driven Development) no repositorio **Insta Follow Manager**. Define o ciclo soberano Red-Green-Refactor para regras de dominio, casos de uso, rotas REST, persistencia e contratos com o frontend, em conformidade com `AGENTS.md`, `docs/engineering-standards.md` e `.agents/rules/insta-testing.mdc`.

---

## 1. Identidade, Autoridade e Principios

- **Soberania do Teste (Test-First):** Nenhuma nova regra de negocio, caso de uso, adapter ou endpoint REST pode ser implementado antes da escrita ou atualizacao do teste automatizado correspondente em estado de falha controlada (Red).
- **Isolamento Deterministico:** Testes unitarios validam comportamento puro e orquestracao sem tocar rede externa, filesystem real ou banco SQLite, utilizando exclusivamente test doubles oficiais (`InMemoryProfileRepository`, `FakeInstagramGateway`).
- **Fidelidade de Fronteira:** Testes de integracao validam contratos reais entre FastAPI, schemas Pydantic, adapters de infraestrutura e persistencia SQLite isolada, alem de garantir alinhamento com os tipos e build `standalone` do frontend Next.js.
- **Codigo de Teste Autoexplicativo:** A intencao de cada cenario e expressa por nomes descritivos, docstrings concisas e estrutura Arrange/Act/Assert separada por linhas em branco, com **zero comentarios** (`#`, `//`, `/* */`).
- **Idioma e Higiene Visual:** **PT-BR** obrigatorio em docstrings, mensagens de assercao, documentacao e commits. **Proibido o uso de emojis** em qualquer artefato do repositorio.

---

## 2. Hard Gates de TDD (Inviolaveis)

Nenhuma entrega comportamental pode ser considerada concluida se violar qualquer gate abaixo:

| Gate | Regra Estrita |
| :--- | :--- |
| **Test-First em Unitarios** | Toda regra nova ou alterada em `backend/src/domain/` ou `backend/src/application/use_cases/` deve nascer a partir de testes escritos ou atualizados previamente em `backend/tests/unit/`. |
| **Uso Obrigatorio de Test Doubles** | Testes unitarios devem utilizar `InMemoryProfileRepository` e `FakeInstagramGateway`, sem conexoes `sqlite3`, chamadas `instagrapi` ou acesso a rede. |
| **Integracao FastAPI + SQLite** | Alteracoes em rotas REST, serializacao Pydantic ou persistencia devem ser validadas em `backend/tests/integration/` contra aplicacao FastAPI e SQLite isolado. |
| **Execucao Obrigatoria da Suite** | Rodar `python scripts/operations/clean_workspace.py --area python --stage test` e obter aprovacao integral antes de encerrar a tarefa. |
| **Zero Comentarios em Testes e Codigo** | 100% proibido inserir comentarios (`#`, `//`, `/* */`) em `backend/tests/`, `backend/src/` e `frontend/src/` (salvo diretivas tecnicas inevitaveis como `# type: ignore[...]` ou `eslint-disable-next-line`). |
| **Alinhamento com Frontend** | Mudancas em payloads HTTP ou contratos da API exigem validacao de tipagem TypeScript e build `standalone` do frontend Next.js. |
| **Paridade com CI** | Todos os testes executados localmente devem permanecer sincronizados com `.pre-commit-config.yaml`, `Makefile` e `.github/workflows/ci.yml`. |

---

## 3. Ciclo Operacional Red-Green-Refactor

```text
[1. RED] Escrever/atualizar teste em backend/tests/unit/ (ou integration/) -> Confirmar falha
    |
    v
[2. GREEN] Implementar codigo minimo em backend/src/ respeitando DDD/Clean/SOLID -> Passar suite
    |
    v
[3. REFACTOR] Refinar nomes, extrair funcoes pequenas e eliminar duplicacao -> Revalidar suite
```

Testes que criam arquivos de sessão, consultam Dockerfiles ou usam SQLite temporário pertencem a `backend/tests/integration/`.

### 3.1 Estrategia por Nivel da Piramide

| Etapa / Diretorio | Escopo de Validacao | Implementacoes e Dubles | Criterio de Aceite |
| :--- | :--- | :--- | :--- |
| **Unitarios (`backend/tests/unit/`)** | Entidades, `NameBucket` (`A-Z`, `0-9`, `SPECIAL` pelo `full_name`), excecoes de dominio e casos de uso em `backend/src/application/use_cases/`. | `InMemoryProfileRepository` e `FakeInstagramGateway` injetados nas portas `ProfileRepository` e `InstagramGateway`. | Zero I/O de rede ou disco; execucao rapida e deterministica para fluxos principais, bordas e falhas. |
| **Integracao (`backend/tests/integration/`)** | Endpoints REST (`fastapi`), schemas (`pydantic`), middleware de logging (`request_id`) e repositorio concreto (`sqlite3`). | Instancia FastAPI de teste + banco SQLite isolado/temporario + dubles/simulacao controlada na fronteira externa do Instagram. | Status HTTP, payloads JSON, persistencia SQLite e traducao de erros validados de ponta a ponta. |
| **Frontend (`frontend/src/`)** | Contratos de consumo da API REST, componentes React/Next.js (App Router, TypeScript) e Tailwind CSS. | Verificacao estatica de tipos TypeScript, linters e empacotamento `standalone`. | Zero erros de tipagem e build `standalone` integro apos qualquer mudanca de contrato. |

---

## 4. Contrato de Test Doubles e Escrita Limpa

### 4.1 Test Doubles Canonicos (`backend/tests/unit/`)
- **`InMemoryProfileRepository`:** Implementa a porta `ProfileRepository` em memoria para validar consultas, persistencia e atualizacoes de estado nos casos de uso sem depender de `sqlite3`.
- **`FakeInstagramGateway`:** Implementa a porta `InstagramGateway` simulando respostas, limites e falhas controladas da integracao com o Instagram sem invocar `instagrapi` nem realizar chamadas de rede.

### 4.2 Estrutura Autoexplicativa (Zero Comentarios)
- **Nome do Teste:** Deve descrever a unidade, a condicao e o comportamento esperado em PT-BR (ex.: `test_executar_caso_de_uso_persiste_perfis_no_repositorio_em_memoria`).
- **Arrange / Act / Assert:** Separar preparacao, acao e verificacao exclusivamente por linhas em branco e variaveis de nome explicito. Nunca escrever `# Arrange`, `# Act`, `# Assert` ou qualquer comentario explicativo.

---

## 5. Anti-Padroes Bloqueados em Revisao

Rejeite imediatamente qualquer entrega que apresente:

1. Implementacao de regra de dominio ou caso de uso antes da criacao ou atualizacao dos testes unitarios em `backend/tests/unit/`.
2. Teste unitario abrindo conexao real com `sqlite3`, lendo arquivos `.db`/`.env`/`session.json` ou instanciando `instagrapi` em vez de usar `InMemoryProfileRepository` e `FakeInstagramGateway`.
3. Alteracao em rota FastAPI ou persistencia SQLite sem teste de integracao correspondente em `backend/tests/integration/`.
4. Encerramento da tarefa sem executar `python scripts/operations/clean_workspace.py --area python --stage test`.
5. Presenca de comentarios inline (`#`) narrando passos em `backend/tests/` ou em `backend/src/`.

---

## 6. Fontes Canonicas e Protocolo de Execucao (Definition of Done)

Antes de iniciar qualquer ciclo de desenvolvimento, consulte `AGENTS.md`, `docs/engineering-standards.md` e `.agents/rules/insta-testing.mdc`. Execute obrigatoriamente na ordem:

1. **Especificar (Red):** Escreva ou atualize os testes unitarios em `backend/tests/unit/` utilizando `InMemoryProfileRepository` e `FakeInstagramGateway` (e testes de integracao FastAPI + SQLite em `backend/tests/integration/`, quando aplicavel), sem comentarios (`#`), e execute para confirmar a falha inicial.
2. **Implementar (Green):** Desenvolva a solucao minima nas camadas adequadas (`domain`, `application`, `infrastructure`, `presentation`) mantendo `backend/src/domain/` puro e zero comentarios em `src` e `infra`.
3. **Refatorar (Refactor):** Ajuste nomes, elimine duplicacoes e garanta funcoes pequenas com responsabilidade unica.
4. **Validar Suite Canonica:** Execute `python scripts/operations/clean_workspace.py --area python --stage test` (alem da validacao de frontend, se houver mudanca de contrato) e confirme aprovacao total.
5. **Versionar:** Registre o commit em PT-BR no formato `tipo(escopo): assunto em portugues` validado por `linters/commitlint.config.mjs`.