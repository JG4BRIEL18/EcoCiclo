# Spec 0001: Usuários e Autenticação

- **Status:** Implementado
- **Requisitos:** RF-15, RF-16, RF-17 e RF-18 do [PRD](../PRD.md)
- **Decisões:** [ADR 0001](../adr/0001-mvt-com-camada-de-service.md), [ADR 0002](../adr/0002-modelo-de-usuario-customizado.md)
- **Depende de:** Nenhuma (especificação inicial de fundação)

Esta especificação define o modelo de identidade do EcoCiclo, com segregação estrita de perfis (Doador Pessoa Física, Doador Pessoa Jurídica e Cooperativa), rotinas de autocadastro com validação de unicidade de e-mail e CNPJ, senhas protegidas, gerenciamento de endereço completo com preenchimento via CEP e mecanismo de inativação com anonimização em conformidade com a LGPD.

## Modelo `Usuario`

Representa o usuário base do sistema, herdando de `django.contrib.auth.models.AbstractUser`.

| Campo | Tipo | Regras |
|---|---|---|
| `tipo` | `CharField(max_length=20)` | Obrigatório. Escolhas: `DOADOR_PF`, `DOADOR_PJ`, `COOPERATIVA`. |
| `telefone` | `CharField(max_length=20)` | Obrigatório. Formato com DDD: `(xx)xxxxx-xxxx` ou `(xx)xxxx-xxxx`. |
| `is_anonimizado` | `BooleanField` | Padrão `False`. Indica se os dados pessoais foram ofuscados por solicitação do titular (LGPD). |

*Constraints e Índices:*
- O campo `email` de `AbstractUser` é configurado como obrigatório e único (`unique=True`).
- Índice em `email` e em `tipo`.

## Modelo `Endereco`

Armazena endereços padronizados com suporte a geolocalização.

| Campo | Tipo | Regras |
|---|---|---|
| `cep` | `CharField(max_length=9)` | Obrigatório. Formato `XXXXX-XXX` ou 8 dígitos. |
| `logradouro` | `CharField(max_length=255)` | Obrigatório. Rua, avenida, travessa etc. |
| `numero` | `CharField(max_length=20)` | Obrigatório. Número ou "S/N". |
| `complemento` | `CharField(max_length=100)` | Opcional (`blank=True`). |
| `bairro` | `CharField(max_length=100)` | Obrigatório. |
| `municipio` | `CharField(max_length=100)` | Obrigatório. |
| `estado` | `CharField(max_length=2)` | Obrigatório. Sigla UF (ex: `AL`, `SP`). |
| `latitude` | `DecimalField(max_digits=9, decimal_places=6)` | Opcional (`null=True, blank=True`). Coordenada obtida para cooperativas. |
| `longitude` | `DecimalField(max_digits=9, decimal_places=6)` | Opcional (`null=True, blank=True`). Coordenada obtida para cooperativas. |

## Modelo `PerfilDoadorPF`

Vinculado exclusivamente a usuários do tipo `DOADOR_PF`.

| Campo | Tipo | Regras |
|---|---|---|
| `usuario` | `OneToOneField(Usuario, on_delete=CASCADE)` | Obrigatório, chave primária reversa. |
| `endereco` | `OneToOneField(Endereco, on_delete=PROTECT)` | Obrigatório. Endereço base de residência. |

## Modelo `PerfilDoadorPJ`

Vinculado a empresas doadoras (`DOADOR_PJ`).

| Campo | Tipo | Regras |
|---|---|---|
| `usuario` | `OneToOneField(Usuario, on_delete=CASCADE)` | Obrigatório. |
| `razao_social` | `CharField(max_length=255)` | Obrigatório. Nome corporativo ou empresarial. |
| `cnpj` | `CharField(max_length=18, unique=True)` | Obrigatório. Formato `XX.XXX.XXX/XXXX-XX`. Validação por algoritmo dos dígitos verificadores. |
| `endereco` | `OneToOneField(Endereco, on_delete=PROTECT)` | Obrigatório. Sede da empresa. |

## Modelo `PerfilCooperativa`

Vinculado a cooperativas e coletores homologados (`COOPERATIVA`).

| Campo | Tipo | Regras |
|---|---|---|
| `usuario` | `OneToOneField(Usuario, on_delete=CASCADE)` | Obrigatório. |
| `razao_social` | `CharField(max_length=255)` | Obrigatório. Nome oficial ou razão social da cooperativa. |
| `cnpj` | `CharField(max_length=18, unique=True)` | Obrigatório. CNPJ validado e único. |
| `horario_atendimento` | `CharField(max_length=100)` | Obrigatório. Ex: "Segunda a Sexta, das 08h às 17h". |
| `tipos_equipamento_aceitos` | `JSONField` | Obrigatório. Lista de tipos que coleta (ex: `["celular", "computador", "bateria"]`). |
| `endereco` | `OneToOneField(Endereco, on_delete=PROTECT)` | Obrigatório. Local de triagem e armazenamento. |

## `UsuarioService`

Centraliza a lógica de criação de contas, validações de unicidade, inativação com anonimização e manipulação de perfis.

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `cadastrar_doador_pf(nome, email, senha, telefone, endereco_dados) -> Usuario` | Cria usuário com tipo `DOADOR_PF` em transação atômica. Normaliza e valida unicidade do e-mail. Criptografa a senha. Cria `Endereco` e associa a `PerfilDoadorPF`. | `EmailJaCadastrado`, `EnderecoInvalido`, `DadosInvalidos` |
| `cadastrar_doador_pj(razao_social, cnpj, email, senha, telefone, endereco_dados) -> Usuario` | Valida dígitos verificadores do CNPJ e sua unicidade. Cria usuário com tipo `DOADOR_PJ`, `Endereco` e `PerfilDoadorPJ`. | `CnpjInvalido`, `CnpjJaCadastrado`, `EmailJaCadastrado`, `EnderecoInvalido` |
| `cadastrar_cooperativa(razao_social, cnpj, email, senha, telefone, horario_atendimento, tipos_aceitos, endereco_dados) -> Usuario` | Valida CNPJ e e-mail. Cria usuário `COOPERATIVA`, associa tipos aceitos e endereço. Tenta obter geolocalização do endereço de forma resiliente. | `CnpjInvalido`, `CnpjJaCadastrado`, `EmailJaCadastrado`, `EnderecoInvalido` |
| `autenticar_e_obter_redirecionamento(usuario) -> str` | Identifica o tipo do usuário e retorna a rota de destino do painel inicial correspondente. | `AcessoNegado` (se inativo) |
| `inativar_e_anonimizar_pf(usuario_id, usuario_solicitante) -> None` | Assegura que o solicitante é o próprio usuário. Desativa a conta (`is_active=False`, `is_anonimizado=True`), remove nome e e-mail substituindo por pseudônimo ("Doador Anonimizado #ID"), e mascara o telefone e dados pessoais, preservando a chave e a amarração histórica com coletas e descarte para fins da PNRS. | `AcessoNegado`, `UsuarioNaoEncontrado` |
| `atualizar_perfil(usuario, dados_atualizacao) -> None` | Atualiza telefone, horário e endereço do próprio usuário. Se cooperativa alterar endereço, reinicia cálculo de coordenadas geográficas. | `EmailJaCadastrado`, `EnderecoInvalido` |

## Forms

- `DoadorPFRegistroForm`: Campos: `nome`, `email`, `senha`, `confirmacao_senha`, `telefone`, `cep`, `logradouro`, `numero`, `complemento`, `bairro`, `municipio`, `estado`. Valida se senhas coincidem e se campos de endereço estão preenchidos.
- `DoadorPJRegistroForm`: Mesmos campos de endereço mais `razao_social`, `cnpj`, `email`, `senha`, `telefone`. Validação formal de formato de CNPJ.
- `CooperativaRegistroForm`: Campos de identificação, CNPJ, `horario_atendimento`, `tipos_equipamento_aceitos` (múltipla escolha) e endereço completo.
- `LoginForm`: `email` e `senha`.

## Rotas (`app_name = "contas"`)

| Rota | Nome | View | Métodos | Acesso |
|---|---|---|---|---|
| `/contas/login/` | `login` | `LoginView` | GET, POST | Público |
| `/contas/logout/` | `logout` | `LogoutView` | POST | Autenticado |
| `/contas/cadastro/doador/` | `cadastro_doador_pf` | `DoadorPFRegistroView` | GET, POST | Público |
| `/contas/cadastro/empresa/` | `cadastro_doador_pj` | `DoadorPJRegistroView` | GET, POST | Público |
| `/contas/cadastro/cooperativa/` | `cadastro_cooperativa` | `CooperativaRegistroView` | GET, POST | Público |
| `/contas/perfil/` | `perfil` | `PerfilView` | GET, POST | Autenticado |
| `/contas/inativar/` | `inativar` | `InativarContaView` | POST | Autenticado (Doador PF) |

## Comportamento

- **`LoginView`:** Exibe o formulário de login no GET. No POST, valida o formulário, autentica via Django Auth e verifica se a conta está ativa. Se as credenciais forem inválidas, exibe mensagem genérica de erro ("E-mail ou senha incorretos"), sem revelar se o e-mail existe na base. Em caso de sucesso, chama `login(request, user)` e redireciona para a tela inicial do perfil do usuário.
- **`LogoutView`:** Aceita unicamente requisições POST com token CSRF válido. Executa `logout(request)` e redireciona para a página de login com mensagem informativa de sucesso.
- **`DoadorPFRegistroView`, `DoadorPJRegistroView`, `CooperativaRegistroView`:** Renderizam o formulário respectivo no GET. No POST, chamam o método correspondente do `UsuarioService`. Em caso de exceções de domínio (`EmailJaCadastrado`, `CnpjJaCadastrado`, `CnpjInvalido`), capturam o erro e alimentam o formulário com o erro específico para orientação do usuário, retornando status 200. Com sucesso, redirecionam para o login com mensagem de boas-vindas.
- **`InativarContaView`:** Recebe confirmação por POST com CSRF. Invoca `UsuarioService.inativar_e_anonimizar_pf`, executa `logout(request)` e redireciona para a home com mensagem de confirmação de anonimização.

## Admin

- Modelos `Usuario`, `PerfilDoadorPF`, `PerfilDoadorPJ` e `PerfilCooperativa` são registrados com busca por e-mail e filtros por tipo.
- Edição direta de senhas ou quebra de anonimização fica desabilitada via interface padrão do Admin.

## Testes

- [x] Autocadastro de doador pessoa física cria usuário, perfil e endereço com sucesso.
- [x] Cadastro com e-mail já existente é recusado com mensagem amigável sem criar registros.
- [x] Cadastro de pessoa jurídica com CNPJ de dígitos verificadores incorretos é bloqueado com erro de validação.
- [x] Cadastro de pessoa jurídica ou cooperativa com CNPJ duplicado é rejeitado.
- [x] Cadastro com campos de endereço obrigatórios em branco é rejeitado pelo formulário.
- [x] Login com credenciais válidas autentica o usuário e redireciona para a área correspondente ao seu perfil.
- [x] Login com senha incorreta é negado com mensagem de erro sem expor existência da conta.
- [x] Logout via requisição GET é rejeitado com status 405 Method Not Allowed.
- [x] Logout via requisição POST autenticada encerra a sessão com sucesso.
- [x] Solicitação de inativação de conta anonimiza dados identificáveis de doador PF e impede novos logins.
- [x] Usuário não consegue alterar os dados de perfil de outro usuário.
