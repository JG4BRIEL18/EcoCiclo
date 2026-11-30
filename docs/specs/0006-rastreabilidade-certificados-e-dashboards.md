# Spec 0006: Rastreabilidade, Certificados e Dashboards

- **Status:** Proposto
- **Requisitos:** RF-11, RF-13, RF-14 e RF-19 do [PRD](../PRD.md)
- **Decisões:** [ADR 0001](../adr/0001-mvt-com-camada-de-service.md)
- **Depende de:** [Spec 0005](0005-triagem-destinacao-e-separacao.md)

Esta especificação define o núcleo de transparência, conformidade ambiental e inteligência de dados do EcoCiclo: a trilha de auditoria e rastreabilidade imutável de ponta a ponta (*append-only*), a emissão do Certificado Ecológico (Selo Verde) com código verificador auditável para empresas e cooperativas parceiras, a consulta pública de autenticidade e os dashboards mensais consolidados de impacto ecológico e operação logística.

## Modelo `HistoricoRastreabilidade`

Linha do tempo append-only com a cadeia de custódia de cada equipamento.

| Campo | Tipo | Regras |
|---|---|---|
| `equipamento` | `ForeignKey(Equipamento, related_name="historico_rastreabilidade", on_delete=CASCADE)` | Obrigatório. |
| `etapa` | `CharField(max_length=50)` | Escolhas: `SOLICITACAO_CRIADA`, `AGENDAMENTO_REALIZADO`, `ACEITE_COOPERATIVA`, `INCLUSAO_ROTA`, `COLETA_CONFIRMADA`, `AVALIACAO_REALIZADA`, `DESTINACAO_DEFINIDA`, `MATERIAL_SEPARADO`, `DESTINACAO_FINALIZADA`. |
| `data_hora` | `DateTimeField` | Preenchido automaticamente com o timestamp do evento. |
| `responsavel` | `CharField(max_length=150)` | Nome ou identificador do usuário ou subsistema que executou a ação. |
| `status_resultante` | `CharField(max_length=30)` | Status do equipamento ou solicitação após o evento. |
| `detalhes` | `TextField` | Opcional (`blank=True`). Informações adicionais do evento. |

*Constraints e Regras de Integridade:*
- O modelo não implementa rotinas de edição ou exclusão. Em cumprimento ao RNF-05 e RS-03, novos registros são estritamente aditivos (*append-only*).

## Modelo `CertificadoSeloVerde`

Certificado oficial emitido para pessoas jurídicas e cooperativas homologadas atestando destinação correta (RF-13).

| Campo | Tipo | Regras |
|---|---|---|
| `codigo_verificador` | `CharField(max_length=32, unique=True)` | Código alfanumérico único gerado pelo sistema. |
| `beneficiario` | `ForeignKey(Usuario, on_delete=PROTECT)` | Obrigatório. Empresa doadora (`DOADOR_PJ`) ou cooperativa parceira. |
| `data_inicio` | `DateField` | Início do período auditado. |
| `data_fim` | `DateField` | Término do período auditado. Deve ser >= `data_inicio`. |
| `quantidade_equipamentos` | `PositiveIntegerField` | Quantidade total de itens com destinação final homologada no período. |
| `peso_total_estimado` | `DecimalField(max_digits=9, decimal_places=2)` | Soma do peso em kg dos equipamentos contemplados. |
| `solicitado_por` | `CharField(max_length=150)` | Usuário responsável pela requisição. |
| `data_emissao` | `DateTimeField` | Timestamp oficial de geração. |
| `conteudo_congelado` | `JSONField` | Snapshot estático e imutável com a relação de equipamentos, tipos, datas de destinação final e cooperativas executoras. |

## `RastreabilidadeService`

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `registrar_etapa(equipamento, etapa, responsavel, status, detalhes="") -> HistoricoRastreabilidade` | Insere novo registro cronológico na trilha de auditoria do equipamento. Operação atômica. | `DadosInvalidos` |
| `consultar_linha_do_tempo(equipamento_id, usuario) -> list[HistoricoRastreabilidade]` | Retorna o histórico ordenado por data ascendente. Garante que o doador veja apenas itens de suas solicitações e a cooperativa veja itens que recolheu. Para outros usuários, responde com erro de permissão/inexistência. | `EquipamentoNaoEncontrado`, `AcessoNegado` |
| `pesquisar_equipamentos(usuario, filtros) -> QuerySet[Equipamento]` | Pesquisa equipamentos filtrando por código, tipo, status e período, restrito ao escopo do usuário autenticado. | Nenhuma |

## `CertificadoService`

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `emitir_selo_verde(usuario_solicitante, data_inicio, data_fim) -> CertificadoSeloVerde` | Veda a emissão para doadores pessoa física (`DOADOR_PF`). Localiza equipamentos finalizados associados ao usuário com data de destinação final no intervalo `[data_inicio, data_fim]`. Se a quantidade for zero, bloqueia com exceção. Gera código criptograficamente seguro, congela o resumo em JSON e persiste o certificado. O documento não pode ser alterado após expedido. | `PerfilNaoElegivel`, `PeriodoSemEquipamentosFinalizados`, `DataInvalida` |
| `validar_autenticidade(codigo_verificador) -> CertificadoSeloVerde` | Retorna o certificado correspondente para validação pública ou emissão de segunda via. | `CertificadoNaoEncontrado` |

## `DashboardService`

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `obter_metricas_doador(doador, ano, mes) -> dict` | Consolida volume descartado por tipo de equipamento, soma de peso estimado, quantidade de solicitações criadas/concluídas no mês e indicadores de conscientização ambiental (ex: economia estimada de recursos e resíduos desviados de aterros). Restrito às operações do doador. | Nenhuma |
| `obter_metricas_cooperativa(cooperativa, ano, mes) -> dict` | Consolida total de coletas agendadas versus coletas confirmadas no mês, volume e peso recolhidos por tipo de eletrônico, distribuição das destinações finais efetuadas e materiais segregados. Restrito às operações da cooperativa. | Nenhuma |

## Forms

- `CertificadoSolicitacaoForm`: Campos `data_inicio` e `data_fim`. Validação garantindo que `data_fim >= data_inicio`.
- `DashboardFiltroForm`: Campos `mes` e `ano`.
- `EquipamentoPesquisaForm`: Campos `codigo`, `tipo_equipamento`, `status`, `data_inicio`, `data_fim`.

## Rotas (`app_name = "inteligencia"`)

| Rota | Nome | View | Métodos | Acesso |
|---|---|---|---|---|
| `/rastreabilidade/equipamento/<int:pk>/` | `linha_do_tempo` | `EquipamentoLinhaTempoView` | GET | Autenticado |
| `/rastreabilidade/pesquisa/` | `pesquisa` | `EquipamentoPesquisaView` | GET | Autenticado |
| `/certificados/solicitar/` | `selo_verde_solicitar` | `SeloVerdeSolicitarView` | GET, POST | Autenticado (Doador PJ ou Cooperativa) |
| `/certificados/validar/<str:codigo>/` | `selo_verde_validar` | `SeloVerdeValidarView` | GET | Público |
| `/dashboards/mensal/` | `dashboard_mensal` | `DashboardMensalView` | GET | Autenticado |

## Comportamento

- **Trilha Cronológica Auditável:** A tela `EquipamentoLinhaTempoView` desenha visualmente os passos do equipamento (solicitação -> agendamento -> aceite -> rota -> recolhimento -> avaliação -> destinação -> destinação final).
- **Emissão Condicionada do Selo Verde:** `SeloVerdeSolicitarView` confere se o solicitante é Empresa (`DOADOR_PJ`) ou Cooperativa. Se um Doador Pessoa Física tentar acessar, é impedido com mensagem clara de que o benefício destina-se a pessoas jurídicas e entidades parceiras. Havendo itens aptos, o certificado é emitido e disponibilizado para download em PDF ou impressão web.
- **Validação Pública de Selo Verde:** A rota `/certificados/validar/<codigo>/` é aberta para qualquer visitante ou órgão de auditoria ambiental, confirmando a autenticidade do selo a partir do snapshot congelado em JSON.
- **Isolamento de Dashboards:** `DashboardMensalView` detecta o perfil do usuário na sessão e invoca o método adequado (`obter_metricas_doador` ou `obter_metricas_cooperativa`), impedindo que métricas de outros atores sejam expostas.

## Admin

- `HistoricoRastreabilidade` e `CertificadoSeloVerde` são registrados com escrita e exclusão bloqueadas no Django Admin.

## Testes

- [ ] Registro de etapas na rastreabilidade cria entradas em ordem cronológica com data e responsável.
- [ ] Doador visualiza a linha do tempo de seus equipamentos.
- [ ] Tentativa de acesso à linha do tempo de equipamento alheio resulta em 404.
- [ ] Doador pessoa física é impedido de solicitar Certificado Selo Verde.
- [ ] Empresa ou cooperativa consegue emitir Selo Verde para período contendo equipamentos com destinação final.
- [ ] Solicitação de Selo Verde para período sem equipamentos finalizados é recusada com mensagem explicativa.
- [ ] Consulta pública por código verificador retorna os dados congelados do certificado válido.
- [ ] Consulta pública com código inexistente retorna 404.
- [ ] Dashboard mensal do doador exibe volume por tipo e soma de peso de seus descartes.
- [ ] Dashboard mensal da cooperativa exibe indicadores operacionais de coleta e destinação.
