# Spec 0004: Atendimento, Rotas e Confirmação de Coleta

- **Status:** Proposto
- **Requisitos:** RF-03, RF-04, RF-05, RF-06 e RF-10 do [PRD](../PRD.md)
- **Decisões:** [ADR 0001](../adr/0001-mvt-com-camada-de-service.md)
- **Depende de:** [Spec 0003](0003-solicitacoes-e-agendamento.md)

Esta especificação define a gestão operacional das solicitações de descarte pelas cooperativas e coletores: consulta a solicitações abertas com revelação progressiva de dados (endereço completo e contato só após aceite), planejamento de rotas com reordenação de paradas e sinalização de itens perigosos (baterias), confirmação presencial de coleta discriminando equipamentos recolhidos e pendentes, e geração de comprovante eletrônico indelével com despacho de notificações multicanal desacopladas.

## Modelo `AtendimentoSolicitacao`

Registra o aceite formal da coleta pela cooperativa.

| Campo | Tipo | Regras |
|---|---|---|
| `solicitacao` | `OneToOneField(SolicitacaoDescarte, on_delete=CASCADE, related_name="atendimento")` | Obrigatório. Relação 1:1 garantindo que apenas uma cooperativa atenda a solicitação. |
| `cooperativa` | `ForeignKey(PerfilCooperativa, on_delete=PROTECT)` | Obrigatório. Cooperativa responsável pelo atendimento. |
| `data_aceite` | `DateTimeField` | Preenchido automaticamente com o timestamp do aceite. |

## Modelo `RotaColeta`

Agrupa as solicitações aceitas que serão recolhidas em uma data específica.

| Campo | Tipo | Regras |
|---|---|---|
| `cooperativa` | `ForeignKey(PerfilCooperativa, on_delete=PROTECT)` | Obrigatório. |
| `data_rota` | `DateField` | Obrigatório. Data em que a rota será executada. |
| `coletor_responsavel` | `CharField(max_length=150)` | Obrigatório. Nome ou identificador do agente de coleta. |
| `alerta_itens_perigosos` | `BooleanField` | Padrão `False`. Marcado automaticamente como `True` se houver bateria na rota. |
| `status` | `CharField(max_length=20)` | Escolhas: `EM_ANDAMENTO`, `CONCLUIDA`. Padrão `EM_ANDAMENTO`. |

## Modelo `ItemRota`

Representa cada ponto de parada da rota de coleta.

| Campo | Tipo | Regras |
|---|---|---|
| `rota` | `ForeignKey(RotaColeta, related_name="paradas", on_delete=CASCADE)` | Obrigatório. |
| `solicitacao` | `ForeignKey(SolicitacaoDescarte, on_delete=PROTECT)` | Obrigatório. |
| `ordem` | `PositiveIntegerField` | Obrigatório. Posição sequencial da parada na rota (1, 2, 3...). |

*Constraints:*
- `UniqueConstraint` em `(rota, solicitacao)` (uma solicitação não pode entrar duas vezes na mesma rota).
- `UniqueConstraint` em `(rota, ordem)` (ordenações não colidentes).

## Modelo `ConfirmacaoColeta`

Registra a execução presencial do recolhimento.

| Campo | Tipo | Regras |
|---|---|---|
| `solicitacao` | `OneToOneField(SolicitacaoDescarte, on_delete=PROTECT)` | Obrigatório. |
| `cooperativa` | `ForeignKey(PerfilCooperativa, on_delete=PROTECT)` | Obrigatório. |
| `data_hora_coleta` | `DateTimeField` | Obrigatório. Momento efetivo do recolhimento presencial. |
| `coletor_responsavel` | `CharField(max_length=150)` | Obrigatório. |
| `observacoes` | `TextField` | Opcional (`blank=True`). Obrigatório se houver itens não recolhidos. |

## Modelo `ComprovanteColeta`

Comprovante oficial emitido pelo sistema, imutável e verificável.

| Campo | Tipo | Regras |
|---|---|---|
| `confirmacao` | `OneToOneField(ConfirmacaoColeta, on_delete=PROTECT)` | Obrigatório. |
| `numero_comprovante` | `CharField(max_length=32, unique=True)` | Código identificador gerado pelo sistema. |
| `data_emissao` | `DateTimeField` | Preenchido automaticamente com o momento de geração. |
| `dados_congelados` | `JSONField` | Snapshot com nome do doador, cooperativa, lista de equipamentos recolhidos e data/hora. |

## `ColetaService`

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `listar_solicitacoes_abertas(cooperativa) -> QuerySet[SolicitacaoDescarte]` | Retorna solicitações em status `AGENDADA`. Se a solicitação teve cooperativa pré-escolhida pelo doador, exibe apenas para aquela cooperativa. A listagem suprime logradouro e telefone, expondo unicamente bairro, município, itens, peso estimado e data pretendida. | Nenhuma |
| `aceitar_solicitacao(solicitacao_id, cooperativa) -> SolicitacaoDescarte` | Valida se a solicitação está em status `AGENDADA`. Cria `AtendimentoSolicitacao` e altera status para `ACEITA`. Remove da visão pública e libera dados de endereço completo e telefone para a cooperativa. | `SolicitacaoNaoDisponivel`, `AcessoNegado` |
| `recusar_solicitacao_direcionada(solicitacao_id, cooperativa) -> SolicitacaoDescarte` | Se a solicitação foi direcionada a esta cooperativa, desvincula a cooperativa escolhida, devolve a solicitação para a fila aberta geral e notifica o doador. | `SolicitacaoNaoDisponivel`, `AcessoNegado` |
| `montar_rota(cooperativa, data_rota, coletor, solicitacao_ids_ordenados) -> RotaColeta` | Cria `RotaColeta` e vincula as solicitações nas posições informadas. Valida se todas as solicitações foram aceitas pela própria cooperativa e agendadas para `data_rota`. Se houver itens perigosos (baterias), marca `alerta_itens_perigosos = True`. | `SolicitacaoInvalidaParaRota`, `DadosInvalidos` |
| `reordenar_paradas(rota_id, cooperativa, nova_ordem_ids) -> None` | Atualiza a sequência de paradas da rota da cooperativa. | `RotaNaoEncontrada`, `AcessoNegado` |
| `confirmar_coleta(solicitacao_id, cooperativa, coletor, equipamentos_recolhidos_ids, data_hora, observacoes) -> ComprovanteColeta` | Valida se a solicitação foi aceita por esta cooperativa. Atualiza o status dos itens recolhidos para `RECOLHIDO`. Caso haja equipamentos da solicitação não selecionados, valida se `observacoes` contém a justificativa e os marca como `NAO_RECOLHIDO`. Atualiza status da solicitação para `COLETADA`, gera o `ComprovanteColeta` e aciona o envio de notificação desacoplada. | `SolicitacaoNaoDisponivel`, `JustificativaObrigatoria`, `AcessoNegado` |
| `obter_comprovante(numero_comprovante, usuario) -> ComprovanteColeta` | Retorna o comprovante se o usuário for o doador titular ou a cooperativa executora. | `ComprovanteNaoEncontrado`, `AcessoNegado` |

## Forms

- `RotaCreateForm`: Campos `data_rota`, `coletor_responsavel`, `solicitacoes` (ModelMultipleChoiceField).
- `ConfirmacaoColetaForm`: Campos `data_hora_coleta`, `coletor_responsavel`, `equipamentos_recolhidos` (ModelMultipleChoiceField), `observacoes`. Valida preenchimento de justificativa quando nem todos os equipamentos forem recolhidos.

## Rotas (`app_name = "coletas"`)

| Rota | Nome | View | Métodos | Acesso |
|---|---|---|---|---|
| `/coletas/abertas/` | `solicitacoes_abertas` | `SolicitacoesAbertasListView` | GET | Cooperativa |
| `/coletas/<int:pk>/aceitar/` | `aceitar` | `SolicitacaoAceitarView` | POST | Cooperativa |
| `/coletas/<int:pk>/recusar/` | `recusar` | `SolicitacaoRecusarView` | POST | Cooperativa |
| `/coletas/rotas/` | `rotas_lista` | `RotaListView` | GET | Cooperativa |
| `/coletas/rotas/nova/` | `rota_criar` | `RotaCreateView` | GET, POST | Cooperativa |
| `/coletas/rotas/<int:pk>/` | `rota_detalhe` | `RotaDetailView` | GET | Cooperativa |
| `/coletas/rotas/<int:pk>/reordenar/` | `rota_reordenar` | `RotaReordenarView` | POST | Cooperativa |
| `/coletas/<int:pk>/confirmar/` | `confirmar` | `ConfirmacaoColetaView` | GET, POST | Cooperativa |
| `/coletas/comprovantes/<str:numero>/` | `comprovante` | `ComprovanteDetailView` | GET | Autenticado (Doador ou Cooperativa) |

## Comportamento

- **Proteção de Privacidade:** Na tela de solicitações abertas, o template nunca recebe nem exibe rua, número ou telefone do doador. Somente após a submissão de `SolicitacaoAceitarView` a cooperativa passa a ter acesso aos dados completos para contato logístico.
- **Sinalização Preventiva em Rota:** Na visualização de rotas, havendo baterias incluídas em qualquer parada, o template estampa tarjeta em vermelho: *"Alerta de Segurança (RF-10): Esta rota contém baterias. Armazene os itens separadamente em compartimento ventilado e livre de atritos."*.
- **Emissão e Tolerância a Falhas:** Após a confirmação da coleta, o sistema gera o comprovante com código verificador e dispara o e-mail/SMS em bloco try/except; se a conexão externa com o servidor de mensagens falhar, a transação da coleta é concluída com sucesso e o usuário acessa o comprovante normalmente via interface web (cumprindo RNF-11).

## Admin

- Modelos `RotaColeta` e `ConfirmacaoColeta` são registrados como somente leitura para consulta dos fiscais do sistema.
- `ComprovanteColeta` possui bloqueio de exclusão e edição no Admin.

## Testes

- [ ] Cooperativa consulta solicitações abertas e não tem acesso a rua, número ou telefone do doador.
- [ ] Solicitação direcionada a uma cooperativa específica não aparece na lista de outras cooperativas.
- [ ] Aceite de solicitação altera status para `ACEITA` e remove a solicitação da fila das demais cooperativas.
- [ ] Recusa de solicitação direcionada devolve o item para a lista aberta e limpa o direcionamento prévio.
- [ ] Montagem de rota com itens que contêm bateria ativa automaticamente `alerta_itens_perigosos = True`.
- [ ] Confirmação de coleta por cooperativa que não aceitou a solicitação é negada com erro de permissão.
- [ ] Confirmação parcial de equipamentos sem preenchimento de observações/justificativa é rejeitada.
- [ ] Confirmação de coleta gera comprovante imutável com número único e snapshot dos dados.
- [ ] Doador titular consegue visualizar seu comprovante de coleta.
- [ ] Outro usuário não autorizado recebe 404/403 ao tentar visualizar comprovante alheio.
