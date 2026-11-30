# Spec 0003: Solicitações de Descarte e Agendamento de Coleta

- **Status:** Implementado
- **Requisitos:** RF-01, RF-02, RF-10 e RF-19 do [PRD](../PRD.md)
- **Decisões:** [ADR 0001](../adr/0001-mvt-com-camada-de-service.md)
- **Depende de:** [Spec 0001](0001-usuarios-e-autenticacao.md), [Spec 0002](0002-cooperativas-e-busca.md)

Esta especificação define o fluxo completo de cadastro de solicitações de descarte e agendamento de coleta por doadores (Pessoas Físicas e Jurídicas), incluindo inclusão de múltiplos equipamentos, validações de peso/tempo de uso, avisos compulsórios de eliminação de dados pessoais em eletrônicos de armazenamento, sinalização automática de materiais perigosos (baterias), regras de cancelamento/remarcação e filtros operacionais de consulta.

## Modelo `SolicitacaoDescarte`

| Campo | Tipo | Regras |
|---|---|---|
| `doador` | `ForeignKey(Usuario, on_delete=PROTECT)` | Obrigatório. Usuário doador (PF ou PJ) proprietário da solicitação. |
| `status` | `CharField(max_length=20)` | Obrigatório. Escolhas: `RASCUNHO`, `AGENDADA`, `ACEITA`, `COLETADA`, `CANCELADA`. Padrão `RASCUNHO`. |
| `data_solicitacao` | `DateField` | Obrigatório. Preenchido automaticamente com a data corrente. |
| `data_agendamento` | `DateField` | Opcional (`null=True, blank=True`). Data pretendida para recolhimento. Deve ser >= hoje. |
| `periodo_agendamento` | `CharField(max_length=20)` | Opcional (`blank=True`). Escolhas: `MANHA`, `TARDE`, `INTEGRAL`. |
| `cooperativa_escolhida` | `ForeignKey(PerfilCooperativa, null=True, blank=True, on_delete=SET_NULL)` | Opcional. Indica cooperativa pré-selecionada pelo doador na busca. |
| `endereco_coleta` | `ForeignKey(Endereco, on_delete=PROTECT)` | Obrigatório. Endereço confirmado pelo doador para realização da coleta. |

*Constraints e Índices:*
- Índice composto em `(doador, status)`.
- Índice em `status` e em `data_agendamento`.

## Modelo `Equipamento`

| Campo | Tipo | Regras |
|---|---|---|
| `solicitacao` | `ForeignKey(SolicitacaoDescarte, related_name="equipamentos", on_delete=CASCADE)` | Obrigatório. Vínculo à solicitação. |
| `tipo` | `CharField(max_length=30)` | Obrigatório. Escolhas: `CELULAR`, `COMPUTADOR`, `TELEVISAO`, `ELETRODOMESTICO`, `CABO`, `BATERIA`. |
| `marca` | `CharField(max_length=100)` | Opcional (`blank=True`). |
| `modelo` | `CharField(max_length=100)` | Opcional (`blank=True`). |
| `estado_conservacao` | `CharField(max_length=100)` | Opcional (`blank=True`). Ex: "Bom", "Danificado", "Inoperante". |
| `peso_estimado` | `DecimalField(max_digits=7, decimal_places=2)` | Opcional (`null=True, blank=True`). Peso em kg. Deve ser > 0 se informado. |
| `tempo_uso_anos` | `PositiveIntegerField` | Opcional (`null=True, blank=True`). Anos de uso. |
| `exige_cuidado_especial` | `BooleanField` | Padrão `False`. Marcado automaticamente como `True` se `tipo == BATERIA`. |
| `status` | `CharField(max_length=20)` | Escolhas: `SOLICITADO`, `RECOLHIDO`, `NAO_RECOLHIDO`, `AVALIADO`, `DESTINADO`, `FINALIZADO`. Padrão `SOLICITADO`. |

*Constraints:*
- `CheckConstraint`: Ao menos um dos campos `peso_estimado` ou `tempo_uso_anos` deve estar preenchido e não nulo.

## `SolicitacaoService`

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `criar_rascunho(doador, endereco_id=None) -> SolicitacaoDescarte` | Cria solicitação com status `RASCUNHO` associada ao endereço padrão do doador. | `DoadorInvalido`, `EnderecoInvalido` |
| `adicionar_equipamento(solicitacao_id, doador, dados_equipamento) -> Equipamento` | Adiciona equipamento ao rascunho. Valida se a solicitação pertence ao doador e está em status `RASCUNHO`. Marca `exige_cuidado_especial=True` caso seja bateria. Valida que peso ou tempo de uso foi preenchido. | `SolicitacaoNaoEncontrada`, `SolicitacaoBloqueada`, `DadosInvalidos` |
| `remover_equipamento(solicitacao_id, equipamento_id, doador) -> None` | Remove equipamento de uma solicitação em rascunho. | `SolicitacaoNaoEncontrada`, `EquipamentoNaoEncontrado`, `SolicitacaoBloqueada` |
| `agendar_coleta(solicitacao_id, doador, data_desejada, periodo, cooperativa_id=None) -> SolicitacaoDescarte` | Verifica se a solicitação tem pelo menos 1 equipamento. Valida que `data_desejada >= timezone.localdate()`. Se `cooperativa_id` for informado, valida se ela aceita os tipos de equipamentos inclusos. Altera status para `AGENDADA`. | `SolicitacaoSemEquipamentos`, `DataInvalida`, `CooperativaIncompativel`, `SolicitacaoBloqueada` |
| `reagendar_coleta(solicitacao_id, doador, nova_data, novo_periodo) -> SolicitacaoDescarte` | Permite remarcação antes da confirmação da coleta (`status in ['AGENDADA', 'ACEITA']`). Se já aceita, desvincula da rota anterior e emite aviso à cooperativa. | `DataInvalida`, `OperacaoNaoPermitida` |
| `cancelar_solicitacao(solicitacao_id, doador) -> SolicitacaoDescarte` | Altera status para `CANCELADA`. Permitido apenas antes da coleta presencial. Se já aceita, notifica cooperativa e remove da rota. | `OperacaoNaoPermitida`, `SolicitacaoNaoEncontrada` |
| `listar_solicitacoes_doador(doador, filtros) -> QuerySet[SolicitacaoDescarte]` | Lista apenas solicitações do doador autenticado, filtrando por código, status, tipo de equipamento ou intervalo de datas. | Nenhuma |
| `obter_detalhe_doador(solicitacao_id, doador) -> SolicitacaoDescarte` | Retorna solicitação e seus equipamentos, garantindo isolamento pelo dono. | `SolicitacaoNaoEncontrada` |

## Forms

- `EquipamentoForm`: Campos `tipo`, `marca`, `modelo`, `estado_conservacao`, `peso_estimado`, `tempo_uso_anos`. Validação no método `clean()` garantindo preenchimento de `peso_estimado` ou `tempo_uso_anos`.
- `AgendamentoForm`: Campos `data_agendamento`, `periodo_agendamento`, `cooperativa_escolhida`. Valida se a data não é retroativa.
- `SolicitacaoFiltroForm`: Campos `codigo`, `tipo_equipamento`, `status`, `data_inicio`, `data_fim`.

## Rotas (`app_name = "solicitacoes"`)

| Rota | Nome | View | Métodos | Acesso |
|---|---|---|---|---|
| `/solicitacoes/` | `lista` | `SolicitacaoListView` | GET | Autenticado (Doador) |
| `/solicitacoes/nova/` | `criar` | `SolicitacaoCreateView` | POST | Autenticado (Doador) |
| `/solicitacoes/<int:pk>/` | `detalhe` | `SolicitacaoDetailView` | GET | Autenticado (Doador) |
| `/solicitacoes/<int:pk>/equipamento/adicionar/` | `adicionar_equipamento` | `EquipamentoAddView` | POST | Autenticado (Doador) |
| `/solicitacoes/<int:pk>/equipamento/<int:equip_pk>/remover/` | `remover_equipamento` | `EquipamentoRemoveView` | POST | Autenticado (Doador) |
| `/solicitacoes/<int:pk>/agendar/` | `agendar` | `SolicitacaoAgendarView` | GET, POST | Autenticado (Doador) |
| `/solicitacoes/<int:pk>/reagendar/` | `reagendar` | `SolicitacaoReagendarView` | POST | Autenticado (Doador) |
| `/solicitacoes/<int:pk>/cancelar/` | `cancelar` | `SolicitacaoCancelarView` | POST | Autenticado (Doador) |

## Comportamento

- **Adição de Eletrônico com Aviso Preventivo:** Na interface de inclusão de equipamento, se o usuário selecionar "Celular" ou "Computador", o template exibe banner de aviso em destaque: *"Atenção: Por segurança e privacidade, apague todos os seus dados e realize a restauração de fábrica antes do descarte."*. Se selecionar "Bateria", exibe alerta de segurança: *"Atenção: Mantenha a bateria isolada em local ventilado e protegido de calor."*.
- **Agendamento:** O doador submete data e período. Caso tente agendar sem equipamentos, a view captura `SolicitacaoSemEquipamentos` e renderiza mensagem clara informando que é obrigatório ao menos um item.
- **Cancelamento/Reagendamento:** Submissões via POST seguro. Se a solicitação já estiver em status `COLETADA`, a tentativa é bloqueada com mensagem orientativa.
- **Consulta Privada:** `SolicitacaoService.obter_detalhe_doador` responde com 404 se um usuário tentar acessar o identificador de solicitação pertencente a outro doador.

## Admin

- `SolicitacaoDescarteAdmin` exibe status, doador, data e permite apenas visualização dos itens, chamando services para eventuais operações homologadas.

## Testes

- [x] Doador cria rascunho de solicitação com sucesso.
- [x] Inclusão de equipamento sem tipo é rejeitada.
- [x] Inclusão de equipamento sem peso estimado e sem tempo de uso é rejeitada.
- [x] Equipamento do tipo Bateria recebe `exige_cuidado_especial = True` automaticamente.
- [x] Tentativa de agendamento de solicitação com zero equipamentos é recusada.
- [x] Agendamento com data retroativa é rejeitado com erro de validação.
- [x] Doador consegue remarcar solicitação antes da coleta ser confirmada.
- [x] Doador consegue cancelar solicitação e seu status passa para `CANCELADA`.
- [x] Doador não consegue visualizar ou alterar solicitações de outro doador (retorna 404).
- [x] Filtro por período e tipo de equipamento retorna apenas solicitações correspondentes.
