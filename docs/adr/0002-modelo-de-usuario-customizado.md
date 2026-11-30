# ADR 0002: Modelo de usuário customizado, perfis e autenticação por e-mail

- **Status:** Aceito
- **Data:** 2026-11-16

## Contexto

O EcoCiclo tem três tipos de usuário com dados diferentes: doador pessoa física, doador pessoa jurídica e cooperativa. O acesso ao sistema é feito por e-mail e senha (RF-18).

A documentação do Django recomenda definir um modelo de usuário customizado ao iniciar o projeto, porque trocá-lo depois das primeiras migrações é trabalhoso.

O `LoginView` do Django é uma generic view, o que a [ADR 0001](0001-mvt-com-camada-de-service.md) não permite.

## Decisão

- Criar o app `contas`, com o modelo `Usuario` herdando de `AbstractUser`. Além dos campos padrão, ele tem `tipo` (`DOADOR_PF`, `DOADOR_PJ` ou `COOPERATIVA`), `telefone`, `is_anonimizado` e `email` único.
- Guardar os dados específicos de cada tipo em modelos de perfil ligados ao usuário por `OneToOneField`: `PerfilDoadorPF`, `PerfilDoadorPJ` e `PerfilCooperativa`. O endereço fica no modelo `Endereco`, também por `OneToOneField` com `on_delete=PROTECT`.
- Autenticar por e-mail sem trocar o `USERNAME_FIELD`: o cadastro grava o e-mail também em `username`, e a view chama `authenticate(username=email, ...)`.
- Definir `AUTH_USER_MODEL = "contas.Usuario"` antes da primeira execução de `migrate`.
- Escrever as views de entrar e sair como classes que herdam de `View`, chamando `login()` e `logout()` na própria view, pois eles alteram a sessão HTTP e precisam de `request`. Essa é uma exceção esperada à delegação para services.
- Na inativação de uma conta de doador pessoa física, os dados pessoais são anonimizados (`is_anonimizado` e `username` no formato `anonimizado_<id>`), e o registro é mantido para não quebrar o histórico das solicitações.

## Consequências

- O código deve referenciar o usuário por `settings.AUTH_USER_MODEL` ou `get_user_model()`, nunca importando `User` diretamente.
- Os perfis ficam em tabelas separadas do usuário. Quem consulta os dados específicos precisa antes verificar o `tipo`.
- Foram descartadas a herança de tabelas (multi-table inheritance) e a troca do `USERNAME_FIELD` por `email`. Ambas exigiriam mais código para o mesmo resultado.
- A validação segura do parâmetro `next` no login é responsabilidade do projeto. Hoje a view sempre redireciona para o perfil. Se passar a respeitar o `next`, deve validá-lo com `url_has_allowed_host_and_scheme`.