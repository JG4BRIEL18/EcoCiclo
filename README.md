# EcoCiclo

Projeto: EcoCiclo - Sistema de Reciclagem de Eletronicos

Alunos: João Gabriel de Oliveira Santos e Thiago Minervino Pereira dos Santos de Araújo

Sistema web de reciclagem de eletrônicos. O EcoCiclo conecta pessoas e empresas que querem descartar equipamentos eletrônicos a cooperativas de reciclagem: o doador solicita o descarte e agenda a coleta, e a cooperativa aceita, monta a rota, confirma a coleta e emite o comprovante.

Projeto acadêmico integrando Engenharia de Software, Banco de Dados e Laboratório de Programação Orientada a Objetos. Não é um sistema para uso real, e todos os usuários de teste são fictícios.

## Funcionalidades

- Cadastro e login (doador pessoa física, doador pessoa jurídica e cooperativa), com perfil e inativação de conta.
- Busca de cooperativas, com filtros.
- Solicitação de descarte com vários equipamentos e aviso para itens que exigem cuidado especial, como baterias.
- Agendamento, reagendamento e cancelamento da coleta.
- Aceite ou recusa de solicitações pela cooperativa.
- Montagem e reordenação de rotas de coleta.
- Confirmação da coleta e emissão do comprovante.

## Tecnologias

- Python e Django (arquitetura MVT com camada de service)
- PostgreSQL, acessado pelo Django ORM (driver `psycopg`)
- HTML, CSS e JavaScript nos templates
- Administração do banco pelo DBeaver

## Como executar

### Pré-requisitos

- Python 3.12 ou mais novo
- PostgreSQL em execução

### Passo a passo (Windows, PowerShell)

1. Crie o banco, em qualquer cliente SQL (como o DBeaver):

   ```sql
   CREATE DATABASE ecociclo;
   ```

2. Crie e ative o ambiente virtual:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   No Linux ou no Mac, ative com `source .venv/bin/activate`.

3. Instale as dependências:

   ```powershell
   pip install -r requirements.txt
   ```

4. Crie o arquivo `.env` a partir do exemplo e preencha os valores (chave secreta e dados do banco):

   ```powershell
   Copy-Item .env.example .env
   ```

5. Crie as tabelas:

   ```powershell
   python manage.py migrate
   ```

6. Opcional: crie um administrador para acessar `/admin/`:

   ```powershell
   python manage.py createsuperuser
   ```

7. Suba o servidor e abra `http://127.0.0.1:8000`:

   ```powershell
   python manage.py runserver
   ```

### Testes

```powershell
python manage.py test
```

O usuário do banco precisa da permissão para criar bancos, pois o Django cria um banco temporário para os testes.

## Principais rotas

| Rota | Descrição |
|---|---|
| `/contas/login/` | Login |
| `/contas/cadastro/doador/` | Cadastro de doador pessoa física |
| `/contas/cadastro/empresa/` | Cadastro de doador pessoa jurídica |
| `/contas/cadastro/cooperativa/` | Cadastro de cooperativa |
| `/contas/perfil/` | Perfil do usuário |
| `/cooperativas/busca/` | Busca de cooperativas |
| `/solicitacoes/` | Solicitações do doador |
| `/coletas/abertas/` | Solicitações abertas (cooperativa) |
| `/coletas/rotas/` | Rotas de coleta (cooperativa) |
| `/admin/` | Painel do administrador |

## Estrutura do projeto

```
core/          configurações e rotas do projeto
contas/        usuário, perfis, endereço e autenticação
cooperativas/  busca e detalhe de cooperativas
solicitacoes/  solicitações de descarte e equipamentos
coletas/       aceite, rotas, confirmação e comprovante
templates/     template base
docs/          PRD, arquitetura, ADRs, specs e estado do projeto
banco/         scripts SQL da disciplina de Banco de Dados
```

## Documentação

- [PRD](docs/prd.md): requisitos do produto
- [Arquitetura](docs/arquitetura.md): regras de cada camada
- [ADRs](docs/adr/): decisões de arquitetura
- [Specs](docs/specs/): especificação de cada funcionalidade
- [Estado atual](docs/state.md): andamento e pendências

## Banco de dados

As tabelas são criadas pelas migrations do Django. Os scripts da disciplina de Banco de Dados (tabelas com as quatro integridades, trigger, índice, view, contas e permissões) estão em `banco/` e devem ser executados em um banco separado do que o Django usa. Veja a [ADR 0004](docs/adr/0004-postgresql-como-banco-de-dados.md).

## Observação

O projeto está configurado para desenvolvimento (`DEBUG = True`), e os e-mails são exibidos no console, sem envio real.
