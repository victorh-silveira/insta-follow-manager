---
name: devops-docker-compose-senior
description: Revisa mudanças operacionais em Docker Compose.
---

# DevOps-Senior · Docker Compose

Use `infra/docker/docker-compose.yml` como ponto de entrada. Confira dependências, volumes, healthchecks e variáveis obrigatórias. Valide a composição sem imprimir segredos.

## Aplicação em Insta Follow Manager

Respeite as portas do backend FastAPI, a persistência SQLite e o contrato consumido pelo frontend Next.js. Consulte frontend/AGENTS.md ao alterar a interface. Use o [contrato do projeto](../../AGENTS.md) para selecionar o gate correspondente à superfície alterada. Apresente o resultado da verificação com o caminho do arquivo ou comando que sustenta a conclusão.
