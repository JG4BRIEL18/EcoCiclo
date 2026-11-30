# ADR 0004: PostgreSQL como banco de dados

- **Status:** Aceito
- **Data:** 2026-11-16

## Contexto

O projeto integra três disciplinas, e a de Banco de Dados exige PostgreSQL, com administração pelo DBeaver e scripts SQL de criação das estruturas (tabelas, trigger, índice, view e contas com permissões). O deploy em produção está fora do escopo ([PRD 0001](../prd.md)).

## Decisão

Usar PostgreSQL, acessado pelo Django ORM por meio do driver `psycopg` 3.

- A conexão é configurada por variáveis de ambiente (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` e `DB_PORT`), lidas do arquivo `.env` com `python-dotenv`. Nenhuma senha fica no código.
- As tabelas do sistema são criadas pelas migrations do Django.
- Os scripts SQL da entrega de Banco de Dados ficam na pasta `banco/`. Eles descrevem a mesma estrutura das tabelas e acrescentam trigger, índice, view, contas e permissões. Eles são executados em um banco separado do que o Django usa.

## Consequências

- É preciso ter um serviço PostgreSQL em execução para rodar o sistema e os testes.
- Os testes do Django criam e apagam um banco `test_<nome>`, então o usuário configurado precisa da permissão `CREATEDB`.
- O esquema existe em duas formas, nas migrations e nos scripts de `banco/`. Ao mudar um model, os scripts devem ser atualizados para continuarem coerentes.
- O arquivo `.env` não deve ser versionado. O `.env.example` mostra as variáveis necessárias, sem valores secretos.