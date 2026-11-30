# Spec 0007: Painel Inicial

- **Status:** Proposto
- **Decisões:** [ADR 0001](../adr/0001-mvt-com-camada-de-service.md), [ADR 0002](../adr/0002-modelo-de-usuario-customizado.md)
- **Depende de:** [Spec 0001](0001-usuarios-e-autenticacao.md), [Spec 0003](0003-solicitacoes-e-agendamento.md), [Spec 0004](0004-atendimento-rotas-e-coleta.md)

Esta especificação define o painel inicial (*dashboard home*) unificado do EcoCiclo acessível pela rota `/painel/` (`painel:inicio`). A página é restrita a usuários autenticados e apresenta conteúdo segmentado de acordo com o perfil do usuário (Doador PF, Doador PJ ou Cooperativa). O app `painel` não possui modelos próprios nem migrações, consumindo dados consolidados pelos services existentes. Também documenta o redirecionamento pós-login com validação segura do parâmetro `next` e a inclusão do item "Início" no menu principal.

## App `painel`

O app `painel` centraliza a orquestração da visualização inicial de boas-vindas do sistema.
- Não define novos modelos (`models.py` não contém classes de modelo persistidas).
- Não gera migrações no banco de dados.
- Toda agregação e recuperação de dados operacionais é delegada ao `PainelService`.

## `PainelService`

Centraliza as consultas e agregações necessárias para renderizar a visão resumida de cada perfil.

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `obter_dados_painel(usuario: Usuario) -> dict` | Identifica o tipo do usuário e despacha para `obter_dados_doador` ou `obter_dados_cooperativa`. Retorna dicionário estruturado para o contexto do template. | `AcessoNegado` (se conta inativa) |
| `obter_dados_doador(usuario: Usuario) -> dict` | Para doadores (PF e PJ):<br>1. `totais_status`: contagem de solicitações agrupadas por status (`rascunho`, `agendada`, `aceita`, `coletada`, `cancelada`).<br>2. `total_equipamentos`: total inteiro de equipamentos vinculados a todas as solicitações do doador.<br>3. `proxima_coleta`: solicitação com status `AGENDADA` ou `ACEITA` com `data_agendamento >= timezone.localdate()`, ordenada por data ascendente (a mais próxima no tempo), ou `None`.<br>4. `ultimas_solicitacoes`: QuerySet limitado às 5 solicitações mais recentes (`ordering = ["-data_solicitacao", "-id"]`) com contagem de equipamentos pré-carregada. | Nenhuma |
| `obter_dados_cooperativa(usuario: Usuario) -> dict` | Para cooperativas homologadas (`perfil_cooperativa`):<br>1. `solicitacoes_abertas_disponiveis`: total de solicitações em status `AGENDADA` disponíveis na região ou direcionadas à cooperativa.<br>2. `rotas_em_andamento`: total de rotas da cooperativa com status `EM_ANDAMENTO`.<br>3. `coletas_confirmadas`: total de coletas confirmadas executadas pela cooperativa.<br>4. `proximas_rotas`: QuerySet das próximas rotas da cooperativa com `data_rota >= timezone.localdate()`, ordenadas por data ascendente, limitadas a 5 registros. | `CooperativaNaoEncontrada` (se perfil não configurado) |

## Rotas (`app_name = "painel"`)

| Rota | Nome | View | Métodos | Acesso |
|---|---|---|---|---|
| `/painel/` | `inicio` | `PainelView` | GET | Autenticado |

## `PainelView`

View baseada em classe que implementa exclusivamente o método `get`:
- Herda de `LoginRequiredMixin, View`.
- Não acessa ORM nem executa lógica de agregação diretamente.
- Invoca `PainelService.obter_dados_painel(request.user)` e injeta o resultado no contexto do template `painel/inicio.html`.

## Template `painel/inicio.html`

Estende `templates/base.html` e renderiza os blocos condicionais com base em `usuario.tipo`:

### Seção do Doador (Pessoa Física e Pessoa Jurídica)
- **Cards de Métricas:**
  - Total por status: Rascunhos, Agendadas, Aceitas, Coletadas e Canceladas.
  - Total geral de equipamentos cadastrados para descarte.
- **Card de Destaque da Próxima Coleta:**
  - Se houver `proxima_coleta`, exibe data formatada, período e status com link para `solicitacoes:detalhe`.
  - Se não houver, exibe aviso informativo com botão para criar nova solicitação.
- **Tabela das 5 Últimas Solicitações:**
  - Código, data de criação, data agendada, quantidade de equipamentos, badge de status e link direto para os detalhes da solicitação.

### Seção da Cooperativa
- **Cards Operacionais:**
  - Solicitações abertas aguardando aceite (com link direto para `/coletas/abertas/`).
  - Rotas de coleta em andamento (com link para `/coletas/rotas/`).
  - Total histórico de coletas confirmadas.
- **Próximas Rotas Agendadas:**
  - Relação das próximas rotas a executar com data, coletor responsável, contagem de paradas, alerta de baterias perigosas e link para a tela da rota.

## Redirecionamento Pós-Login e Segurança

Atualização do fluxo de autenticação documentado na [Spec 0001](0001-usuarios-e-autenticacao.md):

1. **`UsuarioService.autenticar_e_obter_redirecionamento`:**
   - Passa a retornar `"painel:inicio"` como rota padrão para todos os tipos de usuários ativos (Doador PF, Doador PJ e Cooperativa).
2. **`LoginView` (`contas/views.py`):**
   - No método `post`, após autenticação bem-sucedida, obtém o destino padrão chamando `UsuarioService.autenticar_e_obter_redirecionamento(user)`.
   - Verifica se o parâmetro `next` foi enviado na requisição (via query string ou formulário).
   - Valida a segurança da URL de retorno com `django.utils.http.url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()})`.
   - Se `next_url` for seguro e válido, redireciona o usuário para `next_url`.
   - Caso contrário (se ausente, externo ou inseguro), redireciona para `reverse("painel:inicio")`.
3. **`settings.py`:**
   - `LOGIN_REDIRECT_URL = "painel:inicio"`.

## Menu de Navegação (`templates/base.html`)

- Inclusão do item de menu **"Início"** na barra de navegação principal (`navbar-nav` à esquerda), antes de "Meu Perfil", visível exclusivamente para usuários autenticados:
  ```html
  {% if user.is_authenticated %}
      <li class="nav-item">
          <a class="nav-link" href="{% url 'painel:inicio' %}">Início</a>
      </li>
      <li class="nav-item">
          <a class="nav-link" href="{% url 'contas:perfil' %}">Meu Perfil</a>
      </li>
  {% endif %}
  ```

## Testes

- [ ] Visitante não autenticado ao acessar `/painel/` é redirecionado para a tela de login com `?next=/painel/`.
- [ ] Doador pessoa física autenticado acessa `/painel/` com status 200 e visualiza a contagem de solicitações por status e o total de equipamentos.
- [ ] Doador com coletas futuras visualiza o card de destaque da próxima coleta com data e período corretos.
- [ ] Doador sem coletas futuras visualiza mensagem informativa no card de próxima coleta.
- [ ] Lista de últimas solicitações do doador apresenta no máximo 5 itens em ordem decrescente de criação com links para o detalhe.
- [ ] Doador pessoa jurídica autenticado visualiza suas respectivas métricas corporativas no painel.
- [ ] Cooperativa autenticada acessa `/painel/` com status 200 e visualiza contadores de solicitações abertas, rotas em andamento e coletas confirmadas.
- [ ] Cooperativa visualiza as próximas rotas com link para os detalhes de cada roteiro.
- [ ] Doador não tem acesso aos dados operacionais nem visualiza seções de cooperativa na interface.
- [ ] Cooperativa não visualiza blocos e solicitações exclusivos de doador na interface.
- [ ] Login bem-sucedido sem parâmetro `next` redireciona para `/painel/`.
- [ ] Login bem-sucedido com parâmetro `next` interno e seguro (ex: `?next=/solicitacoes/nova/`) redireciona para a URL indicada.
- [ ] Login com parâmetro `next` apontando para host externo ou malicioso (ex: `?next=http://externo.com`) ignora o parâmetro e redireciona com segurança para `/painel/`.
- [ ] Item de navegação "Início" é exibido no menu para usuários logados e direciona para a URL do painel.
