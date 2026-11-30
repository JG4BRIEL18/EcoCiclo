# Spec 0002: Cooperativas e Busca com Mapa

- **Status:** Implementado
- **Requisitos:** RF-20 do [PRD](../PRD.md)
- **Decisões:** [ADR 0001](../adr/0001-mvt-com-camada-de-service.md)
- **Depende de:** [Spec 0001](0001-usuarios-e-autenticacao.md)

Esta especificação define o mecanismo de busca, consulta e visualização geográfica de cooperativas e coletores parceiros do EcoCiclo, com suporte a filtros por localização e materiais aceitos, cálculo de distâncias, tolerância à indisponibilidade de provedor de mapas e proteção absoluta à privacidade (sem armazenamento de histórico de geolocalização e sem exposição de credenciais).

## Modelo `PerfilCooperativa` (Extensão da Spec 0001)

Utiliza o modelo `PerfilCooperativa` e `Endereco` definidos na [Spec 0001](0001-usuarios-e-autenticacao.md). Nenhum novo modelo de persistência é necessário nesta etapa; a lógica operacional concentra-se na consulta e georreferenciamento.

## `CooperativaService`

Centraliza a lógica de consulta, filtragem multicritério, cálculo de distância geográfica e tratamento de contingência de mapas.

| Método | Regra de Negócio | Exceções de Domínio |
|---|---|---|
| `buscar_cooperativas(filtros, origem_lat=None, origem_lon=None) -> list[dict]` | Filtra cooperativas ativas por `municipio`, `bairro`, `cep` ou `tipo_equipamento_aceito`. Se `origem_lat` e `origem_lon` forem fornecidos, calcula a distância em km até cada cooperativa (fórmula de Haversine) e ordena por proximidade. Retorna estritamente dados públicos: identificador, nome, endereço completo, telefone, horário, tipos aceitos, latitude/longitude e distância. Nunca inclui e-mail nem hash de senha. | `ParametroInvalido` |
| `obter_detalhe_publico(cooperativa_id) -> dict` | Retorna as informações cadastrais públicas de uma cooperativa específica para exibição detalhada. | `CooperativaNaoEncontrada` |
| `atualizar_geolocalizacao(cooperativa_id, lat, lon) -> None` | Atualiza as coordenadas geográficas do endereço da cooperativa no banco de dados. | `CooperativaNaoEncontrada`, `CoordenadasInvalidas` |

## Form

- `CooperativaBuscaForm`:
  - Campos: `municipio` (CharField, opcional), `bairro` (CharField, opcional), `cep` (CharField, opcional), `tipo_equipamento` (ChoiceField, opcional), `latitude_origem` (DecimalField, oculto/opcional), `longitude_origem` (DecimalField, oculto/opcional).
  - Valida formato dos campos de texto e garante que coordenadas de geolocalização recebidas via API do navegador estejam dentro dos limites de latitude/longitude válidos (-90 a 90, -180 a 180).

## Rotas (`app_name = "cooperativas"`)

| Rota | Nome | View | Métodos | Acesso |
|---|---|---|---|---|
| `/cooperativas/busca/` | `busca` | `CooperativaBuscaView` | GET | Autenticado (Doador PF ou Doador PJ) |
| `/cooperativas/<int:pk>/` | `detalhe` | `CooperativaDetalheView` | GET | Autenticado |

## Comportamento

- **`CooperativaBuscaView`:**
  - Exibe os filtros de busca no GET. Se parâmetros de consulta forem enviados, valida via `CooperativaBuscaForm` e invoca `CooperativaService.buscar_cooperativas`.
  - Passa para o template a listagem das cooperativas e os pontos georreferenciados para renderização no mapa interativo.
  - A permissão do navegador para capturar geolocalização do doador é estritamente opcional. Se negada pelo usuário, a busca é executada utilizando apenas os filtros textuais (cidade, bairro, CEP).
  - Se a biblioteca ou provedor de mapa estiver indisponível no cliente, a interface oculta o contêiner do mapa e exibe com destaque a listagem estruturada das cooperativas com seus respectivos endereços completos (em cumprimento ao RNF-10).
- **`CooperativaDetalheView`:**
  - Obtém os dados públicos da cooperativa via `CooperativaService.obter_detalhe_publico`. Se inexistente, converte `CooperativaNaoEncontrada` em resposta 404.
  - Permite ao doador iniciar o fluxo de solicitação e agendamento já com a cooperativa pré-selecionada.

## Admin

- Visualização no Admin permite aos operadores verificar cooperativas cadastradas sem coordenadas definidas e disparar manualmente a geocodificação de endereços pendentes.

## Testes

- [x] Usuário não autenticado é redirecionado para a tela de login ao tentar acessar a busca.
- [x] Doador autenticado pesquisa cooperativas informando o tipo de eletrônico aceito e recebe resultados correspondentes.
- [x] Busca por município ou bairro filtra corretamente os registros retornados.
- [x] O dicionário de resposta da busca nunca contém os campos de e-mail de acesso ou senha da cooperativa.
- [x] Quando coordenadas do doador são fornecidas, a distância calculada em km é exibida e os resultados são ordenados por proximidade.
- [x] Quando coordenadas do doador não são enviadas, a busca é processada com sucesso sem cálculo de distância.
- [x] Cooperativas inativadas não aparecem nos resultados de busca pública.
