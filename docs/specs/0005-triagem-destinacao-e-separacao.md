# Spec 0005: Triagem, Destinação e Separação de Materiais

- **Status:** Proposto
- **Requisitos:** RF-07, RF-08, RF-09, RF-12 do [PRD](../PRD.md)
- **Decisões:** [ADR 0001](../adr/0001-mvt-com-camada-de-service.md)
- **Depende de:** [Spec 0004](0004-atendimento-rotas-e-coleta.md)

Esta especificação define o processo pós-coleta executado pelas cooperativas: triagem técnica individual dos eletrônicos, confirmação da destinação sugerida pelo sistema com bloqueio compulsório para eliminação de dados de privacidade em celulares/PCs (RS-05), segregação e pesagem de frações de materiais desmontados e homologação da destinação final com histórico imutável de justificativas em caso de alteração (RS-04).

## Modelo `AvaliacaoEquipamento`

Registra cada avaliação técnica realizada sobre o equipamento.

| Campo | Tipo | Regras |
|---|---|---|
| `equipamento` | `ForeignKey(Equipamento, related_name="avaliacoes", on_delete=CASCADE)` | Obrigatório. Vínculo ao equipamento coletado. |
| `cooperativa` | `ForeignKey(PerfilCooperativa, on_delete=PROTECT)` | Obrigatório. Cooperativa avaliadora. |
| `resultado` | `CharField(max_length=20)` | Obrigatório. Escolhas: `REUTILIZAR`, `REPARAR`, `RECICLAR`, `DESCARTAR`. |
| `observacoes` | `TextField` | Opcional (`blank=True`). Diagnóstico técnico. |
| `avaliador` | `CharField(max_length=150)` | Obrigatório. Técnico responsável pela avaliação. |
| `data_avaliacao` | `DateTimeField` | Preenchido automaticamente com o timestamp da análise. |

## Modelo `DestinacaoEquipamento`

Define a rota planejada para o equipamento com base na triagem.

| Campo | Tipo | Regras |
|---|---|---|
| `equipamento` | `OneToOneField(Equipamento, related_name="destinacao_prevista", on_delete=CASCADE)` | Obrigatório. Relação 1:1. |
| `cooperativa` | `ForeignKey(PerfilCooperativa, on_delete=PROTECT)` | Obrigatório. |
| `destinacao_prevista` | `CharField(max_length=30)` | Obrigatório. Escolhas: `REUTILIZACAO`, `CONSERTO`, `DESMONTAGEM`, `RECICLAGEM`, `DESCARTE_ADEQUADO`. |
| `data_prevista` | `DateField` | Obrigatório. Previsão de conclusão do processamento. |
| `dados_pessoais_apagados` | `BooleanField` | Padrão `False`. Obrigatório `True` para celulares e computadores em reutilização/conserto. |
| `responsavel_apagamento` | `CharField(max_length=150)` | Obrigatório se `dados_pessoais_apagados=True`. |
| `data_confirmacao_apagamento` | `DateTimeField` | Registrado automaticamente no momento da confirmação. |

## Modelo `MaterialSeparado`

Representa lotes de matérias-primas e componentes extraídos de equipamentos desmontados.

| Campo | Tipo | Regras |
|---|---|---|
| `equipamento_origem` | `ForeignKey(Equipamento, related_name="materiais_separados", on_delete=PROTECT)` | Obrigatório. Equipamento pai de onde a fração foi segregada. |
| `codigo_material` | `CharField(max_length=32, unique=True)` | Código identificador gerado pelo sistema. |
| `tipo_material` | `CharField(max_length=50)` | Obrigatório. Escolhas: `METAL`, `PLASTICO`, `PLACA_CIRCUITO`, `VIDRO`, `OUTROS`. |
| `quantidade` | `DecimalField(max_digits=9, decimal_places=3)` | Obrigatório. Quantidade/peso. Deve ser estritamente > 0. |
| `unidade_medida` | `CharField(max_length=10)` | Padrão `"kg"`. |
| `data_separacao` | `DateField` | Preenchido com a data do registro. |

*Constraints:*
- `CheckConstraint`: `quantidade > 0` (impede peso zero ou negativo).

## Modelo `DestinacaoFinal`

Consolida o encerramento do ciclo de vida ambiental do equipamento.

| Campo | Tipo | Regras |
|---|---|---|
| `equipamento` | `OneToOneField(Equipamento, related_name="destinacao_final", on_delete=PROTECT)` | Obrigatório. |
| `cooperativa` | `ForeignKey(PerfilCooperativa, on_delete=PROTECT)` | Obrigatório. |
| `destinacao` | `CharField(max_length=30)` | Obrigatório. Escolhas: `REUTILIZADO`, `REPARADO`, `DESMONTADO`, `RECICLADO`, `DESCARTADO`. |
| `data_finalizacao` | `DateField` | Obrigatório. Data do encerramento do processamento. |
| `destinatario_final` | `CharField(max_length=255)` | Opcional (`blank=True`). Empresa parceira receptora ou destinação final. |

## Modelo `HistoricoAlteracaoDestinacao`

Trilha de auditoria para modificações excepcionais na destinação final (atende RS-04).

| Campo | Tipo | Regras |
|---|---|---|
| `destinacao_final` | `ForeignKey(DestinacaoFinal, related_name="alteracoes", on_delete=CASCADE)` | Obrigatório. |
| `destinacao_anterior` | `CharField(max_length=30)` | Valor prévio. |
| `destinacao_nova` | `CharField(max_length=30)` | Novo valor estabelecido. |
| `justificativa` | `TextField` | Obrigatório. Motivo formal detalhado da mudança. |
| `responsavel` | `CharField(max_length=150)` | Operador que realizou a mudança. |
| `data_alteracao` | `DateTimeField` | Preenchido automaticamente com o momento da alteração. |

## `ProcessamentoService`

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `avaliar_equipamento(equipamento_id, cooperativa, resultado, observacoes, avaliador) -> AvaliacaoEquipamento` | Valida se o equipamento foi recolhido por esta cooperativa e se o status é compatível (`RECOLHIDO` ou `AVALIADO`). Cria registro em `AvaliacaoEquipamento` e atualiza status do item para `AVALIADO`. | `EquipamentoInvalido`, `AcessoNegado` |
| `sugerir_destinacao(resultado_avaliacao) -> str` | Retorna destinação sugerida: `REUTILIZAR` -> `REUTILIZACAO`; `REPARAR` -> `CONSERTO`; `RECICLAR` -> `DESMONTAGEM`; `DESCARTAR` -> `DESCARTE_ADEQUADO`. | Nenhuma |
| `confirmar_destinacao(equipamento_id, cooperativa, destinacao, data_prevista, dados_apagados=False, responsavel=None) -> DestinacaoEquipamento` | Se o equipamento for celular ou computador e a destinação for `REUTILIZACAO` ou `CONSERTO`, bloqueia caso `dados_apagados` seja falso ou `responsavel` esteja vazio (RS-05). Salva `DestinacaoEquipamento` e altera status do item para `DESTINADO`. | `ConfirmacaoDadosObrigatoria`, `AcessoNegado` |
| `registrar_separacao_material(equipamento_id, cooperativa, tipo_material, quantidade) -> MaterialSeparado` | Valida se a quantidade é estritamente positiva. Gera código único e associa a fração ao equipamento original em desmontagem. | `QuantidadeInvalida`, `AcessoNegado` |
| `homologar_destinacao_final(equipamento_id, cooperativa, destinacao, data_final, destinatario=None, justificativa=None, operador=None) -> DestinacaoFinal` | Se a destinação final estiver sendo criada pela primeira vez, cria o registro e atualiza status do equipamento para `FINALIZADO`. Se o registro já existir e a destinação estiver mudando, valida obrigatoriedade de `justificativa`, registrando a transição em `HistoricoAlteracaoDestinacao` com a versão anterior preservada. | `JustificativaObrigatoria`, `EquipamentoInvalido`, `AcessoNegado` |

## Forms

- `AvaliacaoForm`: Campos `resultado`, `observacoes`, `avaliador`.
- `DestinacaoForm`: Campos `destinacao_prevista`, `data_prevista`, `dados_pessoais_apagados`, `responsavel_apagamento`.
- `MaterialSeparadoForm`: Campos `tipo_material`, `quantidade`. Valida `quantidade > 0`.
- `DestinacaoFinalForm`: Campos `destinacao`, `data_finalizacao`, `destinatario_final`, `justificativa_alteracao`.

## Rotas (`app_name = "processamento"`)

| Rota | Nome | View | Métodos | Acesso |
|---|---|---|---|---|
| `/processamento/equipamentos/` | `lista` | `EquipamentoTriagemListView` | GET | Cooperativa |
| `/processamento/equipamento/<int:pk>/avaliar/` | `avaliar` | `AvaliacaoCreateView` | GET, POST | Cooperativa |
| `/processamento/equipamento/<int:pk>/destinar/` | `destinar` | `DestinacaoCreateView` | GET, POST | Cooperativa |
| `/processamento/equipamento/<int:pk>/materiais/` | `materiais` | `MaterialSeparacaoView` | GET, POST | Cooperativa |
| `/processamento/equipamento/<int:pk>/finalizar/` | `finalizar` | `DestinacaoFinalView` | GET, POST | Cooperativa |

## Comportamento

- **Triagem Aditiva:** Ao avaliar o equipamento, a operação adiciona uma nova entrada sem apagar avaliações anteriores, viabilizando reavaliações técnicas sucessivas.
- **Proteção de Privacidade (RS-05):** Ao submeter `DestinacaoCreateView` para celulares e computadores com destino a reuso ou conserto, o formulário exige a confirmação do checkbox "Confirmo que todos os dados pessoais do antigo proprietário foram integralmente apagados" e o nome do técnico responsável. Caso omitido, o sistema impede a gravação e retorna erro orientativo claro.
- **Auditoria de Destinação Final (RS-04):** Ao modificar uma destinação final já salva em `DestinacaoFinalView`, a view verifica a presença do campo de justificativa. Se ausente, impede o salvamento; se presente, persiste a alteração gerando o histórico vinculado.

## Admin

- `AvaliacaoEquipamento`, `MaterialSeparado` e `HistoricoAlteracaoDestinacao` são registrados como somente leitura no Admin.

## Testes

- [ ] Cooperativa avalia equipamento recolhido e status avança para `AVALIADO`.
- [ ] Nova avaliação não sobrescreve a anterior no histórico do equipamento.
- [ ] O sistema sugere a destinação padrão correspondente ao resultado da avaliação.
- [ ] Tentativa de destinar computador ou celular para reutilização sem confirmar apagamento de dados é recusada.
- [ ] Confirmação de destinação com dados apagados é processada e grava data e responsável pelo apagamento.
- [ ] Registro de material separado com quantidade <= 0 é bloqueado.
- [ ] Registro de material separado válido gera código único e vínculo com equipamento de origem.
- [ ] Registro de destinação final altera status do equipamento para `FINALIZADO`.
- [ ] Alteração de destinação final sem justificativa é recusada.
- [ ] Alteração de destinação final com justificativa grava histórico mantendo o valor anterior.
