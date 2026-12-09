## Resumo da Mudanca

Descreva de forma objetiva o que foi alterado e o porquê.

## Checklist de Engenharia

- [ ] Arquitetura respeitada (DDD / Clean Architecture / SOLID — dominio puro sem imports de infra).
- [ ] Testes automatizados adicionados/atualizados (TDD).
- [ ] Mensagens de commit seguem Conventional Commits em PT-BR (`linters/commitlint.config.mjs`).
- [ ] O título do PR segue `tipo(escopo): assunto em português` e pode ser usado como assunto do commit de merge.
- [ ] Pre-commit / CI local executado (`python scripts/operations/clean_workspace.py --area python --stage test`).
- [ ] Documentacao em `docs/` atualizada (se aplicavel).
