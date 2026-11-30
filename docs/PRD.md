# PRD 0001: Sistema de Reciclagem de Eletrônicos (EcoCiclo)

- **Status:** Proposto
- **Data:** 2026-11-16
- **Especificações:**
  - [Spec 0001: Usuários e Autenticação](specs/0001-usuarios-e-autenticacao.md) (RF-15, RF-16, RF-17, RF-18)
  - [Spec 0002: Cooperativas e Busca com Mapa](specs/0002-cooperativas-e-busca.md) (RF-20)
  - [Spec 0003: Solicitações de Descarte e Agendamento de Coleta](specs/0003-solicitacoes-e-agendamento.md) (RF-01, RF-02, RF-10, RF-19)
  - [Spec 0004: Atendimento, Rotas e Confirmação de Coleta](specs/0004-atendimento-rotas-e-coleta.md) (RF-03, RF-04, RF-05, RF-06, RF-10)
  - [Spec 0005: Triagem, Destinação e Separação de Materiais](specs/0005-triagem-destinacao-e-separacao.md) (RF-07, RF-08, RF-09, RF-12)
  - [Spec 0006: Rastreabilidade, Certificados e Dashboards](specs/0006-rastreabilidade-certificados-e-dashboards.md) (RF-11, RF-13, RF-14, RF-19)

## Objetivo

O **EcoCiclo (Sistema de Reciclagem de Eletrônicos)** é uma plataforma web desenvolvida para intermediar e coordenar a logística reversa de lixo eletrônico, conectando pessoas físicas e empresas geradoras de resíduos (Doadores) a cooperativas de reciclagem e coletores especializados.

O sistema organiza o processo de ponta a ponta: desde a solicitação de descarte e agendamento de coleta, passando pela montagem otimizada de rotas e confirmação de recebimento com emissão de comprovante, até a triagem técnica dos equipamentos, reaproveitamento de componentes e destinação final ambientalmente correta. Além de assegurar total conformidade com a Política Nacional de Resíduos Sólidos (PNRS - Lei nº 12.305/2010) e com a Lei Geral de Proteção de Dados Pessoais (LGPD - Lei nº 13.709/2018), a plataforma confere transparência e confiabilidade por meio de uma trilha de rastreabilidade imutável, emissão do Certificado Ecológico (Selo Verde) para parceiros e dashboards consolidados de conscientização e operação.

## Perfis de uso

| Perfil | Quem é | O que precisa fazer |
|---|---|---|
| **Doador (Pessoa Física)** | Indivíduo que possui equipamentos eletrônicos em desuso e deseja descartá-los de forma consciente e segura. | Realizar autocadastro simplificado; criar solicitações de descarte especificando os equipamentos; agendar e gerenciar coletas; buscar cooperativas por proximidade geográfica em lista e mapa interativo; consultar seus comprovantes de recolhimento; acompanhar a linha do tempo de rastreabilidade de seus itens e visualizar o painel mensal com indicadores de conscientização e histórico de descartes. |
| **Doador (Pessoa Jurídica / Empresa)** | Empresa ou instituição geradora de resíduos eletrônicos que necessita de comprovação legal e ambiental da destinação de seus ativos de TI. | Realizar autocadastro corporativo informando CNPJ e endereço completo; criar solicitações em lotes e agendar coletas; escolher cooperativas homologadas; gerenciar comprovantes; acompanhar a rastreabilidade detalhada dos equipamentos descartados; visualizar relatórios analíticos de volume e peso; e solicitar a emissão do Certificado Ecológico (Selo Verde) para homologação ambiental e relatórios de sustentabilidade. |
| **Cooperativa / Coletor** | Cooperativa de catadores, coletor autônomo ou empresa recicladora responsável pela logística de coleta, triagem e processamento dos eletrônicos. | Realizar autocadastro com dados cadastrais, horários de funcionamento e tipos de materiais aceitos; consultar solicitações abertas e direcionadas; aceitar solicitações de coleta liberando dados de contato do doador; planejar e ordenar rotas diárias de recolhimento com avisos de materiais perigosos; confirmar a coleta presencial gerando comprovante; realizar triagem e avaliação técnica dos equipamentos; confirmar a destinação sugerida (reutilização, conserto, desmontagem, reciclagem ou descarte); atestar a remoção definitiva de dados pessoais em celulares e computadores; registrar materiais segregados na desmontagem; homologar a destinação final com justificativa formal para mudanças; analisar métricas operacionais no dashboard mensal; e solicitar o Certificado Ecológico (Selo Verde) de suas atividades. |
| **Sistema (Processos Automatizados)** | Mecanismos de automação do EcoCiclo que executam regras de negócio sem intervenção direta do usuário. | Atribuir códigos identificadores únicos a solicitações, equipamentos, comprovantes e certificados; sugerir destinações coerentes com a avaliação técnica; detectar e alertar riscos de manuseio para baterias e materiais perigosos; geocodificar endereços para plotagem em mapa; gerar comprovantes eletrônicos e disparar notificações multicanal (e-mail, SMS ou plataforma); calcular distâncias entre doador e cooperativas; e registrar etapas cronológicas e imutáveis na trilha de auditoria e rastreabilidade. |

## Requisitos funcionais

### Autenticação e Gestão de Usuários

- **RF-15 (Cadastro do doador pessoa física):** O doador pessoa física realiza seu autocadastro no sistema informando nome completo, e-mail de acesso, senha, telefone de contato e endereço completo (logradouro, número, bairro, município, estado e CEP). O sistema valida a unicidade do e-mail, armazena a senha de forma protegida sem texto aberto e impede o salvamento de cadastros com dados de endereço incompletos. Em conformidade com a LGPD, o cadastro não solicita documentos sensíveis desnecessários. O sistema não permite a exclusão física do cadastro para não comprometer o histórico de rastreabilidade ambiental; havendo requisição do titular, a conta é inativada e os dados pessoais identificáveis são anonimizados.
- **RF-16 (Cadastro do doador pessoa jurídica):** O doador pessoa jurídica realiza seu autocadastro corporativo informando razão social/nome, CNPJ, e-mail corporativo, senha, telefone e endereço completo com CEP. O sistema executa algoritmo de validação dos dígitos verificadores do CNPJ, assegura que nem o CNPJ nem o e-mail estejam previamente cadastrados e armazena a senha com proteção criptográfica. O cadastro é inativável mediante solicitação, preservando-se intacto o histórico de coletas e equipamentos associados.
- **RF-17 (Cadastro da cooperativa):** A cooperativa ou coletor cadastra-se na plataforma informando nome/razão social, CNPJ, telefone, endereço completo com CEP, horário de atendimento ao público, um ou mais tipos de equipamentos eletrônicos aceitos, e-mail de acesso e senha. O sistema valida os dígitos do CNPJ, garante a unicidade de CNPJ e e-mail e obtém as coordenadas geográficas (latitude e longitude) a partir do endereço para posicionamento no mapa. Caso o serviço externo de mapas esteja temporariamente inoperante, o cadastro é salvo e a captura de coordenadas geográficas é adiada para tentativa posterior. Quando o endereço for alterado, o sistema recalcula automaticamente a nova coordenada no mapa. O cadastro é inativável mantendo histórico de operações.
- **RF-18 (Acesso e segregação de perfis):** Todo usuário autentica-se na plataforma fornecendo e-mail e senha cadastrados. O sistema valida as credenciais contra a base protegida, rejeita senhas inválidas com mensagem explicativa e direciona o usuário exclusivamente para os módulos, visualizações e operações autorizadas para o seu perfil específico (Doador PF, Doador PJ ou Cooperativa).

### Solicitação e Agendamento de Coleta

- **RF-01 (Solicitação de descarte):** O doador autenticado registra uma solicitação contendo um ou mais equipamentos eletrônicos para descarte. Para cada equipamento, é obrigatória a seleção do tipo de resíduo: celular, computador, televisão, eletrodoméstico, cabo ou bateria. O doador pode registrar marca, modelo e estado de conservação/qualidade, sendo obrigatório o preenchimento de ao menos um dos seguintes campos: estimativa de peso (kg) ou tempo de uso (anos). O sistema atribui um código único para a solicitação e um código numérico exclusivo para cada item cadastrado. Se o usuário incluir celular ou computador, o sistema exibe alerta formal orientando-o a apagar todos os dados pessoais antes da entrega. Se incluir bateria, o sistema ativa imediatamente os protocolos e avisos de cuidado especial com itens perigosos (RF-10). O sistema impede o salvamento de solicitações sem nenhum equipamento ou com itens sem tipo definido.
- **RF-02 (Agendamento da coleta):** O doador informa a data desejada (rejeitando datas anteriores ao dia atual) e o período pretendido para o recolhimento (por exemplo, manhã ou tarde), confirma o endereço de coleta pré-carregado de seu cadastro e pode, opcionalmente, selecionar uma cooperativa de preferência identificada na busca (RF-20). Ao agendar, a solicitação recebe o status "agendada" e torna-se elegível para atendimento. O doador pode remarcar a data/período ou cancelar a solicitação (alterando seu status para "cancelada") a qualquer momento antes da confirmação da coleta pela cooperativa (RF-05); caso a solicitação já tenha sido aceita por uma cooperativa, o sistema notifica a cooperativa responsável e remove o agendamento da rota da data anterior.

### Atendimento e Rotas de Coleta

- **RF-03 (Atendimento de solicitações):** A cooperativa visualiza a lista de solicitações em aberto, apresentando tipos de itens, quantidade total, estimativa de peso acumulado, bairro, cidade, data pretendida e período, mantendo em sigilo o endereço exato e os dados de contato do doador. Caso o doador tenha direcionado a solicitação a uma cooperativa específica, o registro aparece unicamente para essa cooperativa, que pode aceitá-lo ou recusá-lo; em caso de recusa, a solicitação retorna à listagem pública aberta e o doador é informado. Ao aceitar uma solicitação aberta ou direcionada, o status é alterado para "aceita", registra-se o vínculo com a cooperativa e a data do aceite, o item é removido imediatamente da visualização das demais cooperativas e o endereço completo e telefone do doador são liberados para a cooperativa responsável.
- **RF-04 (Montagem de rotas de coleta):** A cooperativa organiza sua escala diária de trabalho criando uma rota para uma data específica, composta exclusivamente por solicitações aceitas por ela e agendadas para aquele dia. A cooperativa pode ordenar livremente a sequência de paradas de recolhimento e atribuir o coletor responsável. Se qualquer das solicitações da rota contiver bateria ou outro material perigoso, o sistema emite alerta obrigatório de segurança no manuseio e transporte durante a montagem e visualização da rota (RF-10).
- **RF-05 (Confirmação da coleta presencial):** A cooperativa responsável registra a conclusão do recolhimento presencial dos equipamentos, informando a data e a hora da coleta, o coletor executor e marcando quais equipamentos foram efetivamente recolhidos. Caso algum equipamento não seja recolhido, a cooperativa registra obrigatoriamente a justificativa no campo de observações, mantendo os itens ausentes com status de não recolhidos. Ao salvar a confirmação, o status da solicitação avança para "coletada" e o sistema dispara a emissão automática do comprovante (RF-06).
- **RF-06 (Emissão de comprovante de coleta):** Imediatamente após a confirmação da coleta, o sistema gera de forma automática e indelével um comprovante numerado contendo: código do comprovante, identificação do doador, identificação da cooperativa, lista discriminada de equipamentos recolhidos e data/hora do recolhimento. O comprovante é enviado ao doador por e-mail, SMS ou notificação interna na plataforma, ficando permanentemente disponível para consulta e download na conta do doador.

### Avaliação, Destinação e Separação de Materiais

- **RF-07 (Avaliação técnica dos equipamentos):** Após a coleta, a cooperativa que efetuou o recolhimento analisa tecnicamente cada equipamento individualmente e registra obrigatoriamente o resultado da triagem entre as seguintes opções: reutilizar, reparar, reciclar ou descartar, registrando notas observacionais, o operador responsável e a data da análise. Novas avaliações sobre o mesmo equipamento não sobrescrevem as anteriores, sendo registradas como novas entradas no histórico.
- **RF-08 (Definição de destinação):** Para cada equipamento ou componente avaliado, o sistema sugere a destinação padrão correspondente ao resultado da triagem técnica (reutilização para "reutilizar"; conserto para "reparar"; desmontagem ou reciclagem para "reciclar"; descarte adequado para "descartar"), a qual deve ser formalmente confirmada pela cooperativa com indicação da data prevista. Para equipamentos do tipo celular ou computador destinados a reutilização ou conserto, o sistema bloqueia a confirmação até que a cooperativa assinale formalmente a confirmação de que todos os dados pessoais do antigo proprietário foram completamente destruídos/apagados, gravando a identidade do responsável e a data da confirmação. Nenhum equipamento com avaliação concluída pode permanecer sem destinação confirmada.
- **RF-09 (Separação e pesagem de materiais desmontados):** Quando um equipamento tiver destinação de desmontagem, a cooperativa registra os lotes de materiais e frações obtidos (metais ferrosos/não-ferrosos, plásticos, placas de circuito impresso, vidro etc.), informando tipo de material, quantidade e peso estritamente superiores a zero. Cada material separado recebe identificador próprio gerado pelo sistema e mantém vínculo de rastreabilidade com o equipamento de origem, tornando-se apto para receber destinação individualizada conforme o RF-08.
- **RF-10 (Sinalização de materiais e baterias perigosas):** O sistema classifica automaticamente baterias e componentes com substâncias tóxicas ou inflamáveis como materiais de cuidado especial. Durante a criação da solicitação pelo doador, o sistema emite instrução preventiva (armazenar isoladamente em ambiente ventilado e protegido de calor). Durante o planejamento e execução da rota pela cooperativa, exibe aviso de precaução no transporte para evitar superaquecimento e curto-circuito. O sistema disponibiliza uma listagem dedicada para consulta e gestão de todos os itens com classificação de periculosidade.
- **RF-12 (Homologação da destinação final):** A cooperativa registra o encerramento do ciclo do equipamento selecionando a destinação final definitiva entre: reutilizado, reparado, desmontado, reciclado ou descartado, acompanhado da data e, opcionalmente, da entidade receptora externa ("enviado para"). Ao salvar, o equipamento assume o status "finalizado". Qualquer alteração posterior na destinação final exige o preenchimento de justificativa formal obrigatória, sendo o valor antecedente preservado no histórico de auditoria.

### Rastreabilidade, Certificação e Dashboards

- **RF-11 (Rastreabilidade completa de equipamentos):** O sistema mantém uma linha do tempo cronológica ininterrupta e imutável para cada equipamento, cobrindo todas as fases de seu ciclo de vida: solicitação, agendamento, aceite, rota de coleta, recolhimento, avaliação técnica, definição de destinação, separação de materiais e destinação final homologada. Cada evento armazena a etapa, a data e hora do registro, o responsável pela ação e o status resultante. Os doadores visualizam a trilha completa de seus equipamentos descartados e as cooperativas consultam os itens por elas processados. O sistema proíbe qualquer operação de exclusão ou edição retroativa dos registros históricos.
- **RF-13 (Certificado Ecológico - Selo Verde):** O sistema emite, mediante solicitação de empresas doadoras parceiras ou cooperativas cadastradas, o Certificado Ecológico (Selo Verde) relativo a um intervalo de datas selecionado. O certificado computa exclusivamente os equipamentos cuja destinação final tenha sido comprovadamente finalizada (RF-12) dentro do período informado. O documento recebe um código verificador alfanumérico único gerado pelo sistema, a data de emissão, o solicitante e o resumo dos resíduos destinados, tornando-se imutável após sua expedição. O sistema veda a emissão do certificado para pessoas físicas e para itens com destinação pendente.
- **RF-14 (Dashboards analíticos mensais):** O sistema disponibiliza visões consolidadas mensais segmentadas por usuário: o doador visualiza o total de solicitações, volume por tipo de equipamento, soma das estimativas de peso e indicadores de conscientização ambiental sobre a pegada de seus descartes; a cooperativa visualiza métricas operacionais relativas a coletas agendadas e concluídas, peso total coletado, balanço de triagem e destinações finais efetuadas. A visualização é restrita estritamente aos dados das operações do próprio usuário autenticado.
- **RF-19 (Pesquisa e filtros operacionais):** O usuário autenticado pesquisa e filtra suas solicitações e equipamentos cadastrados utilizando como critérios combináveis: código identificador, tipo de equipamento eletrônico, status operacional e intervalo de datas (período). O sistema restringe as consultas aos registros pertencentes à própria conta do usuário.

### Busca de Cooperativas e Geolocalização

- **RF-20 (Busca e mapa interativo de cooperativas):** O doador autenticado realiza buscas por cooperativas e coletores parceiros aplicando filtros por município, bairro, CEP ou tipos de equipamentos eletrônicos aceitos. O sistema exibe os resultados coincidentes tanto em listagem textual quanto em mapa geográfico interativo, apresentando nome da cooperativa, endereço completo, telefone de atendimento, horário de funcionamento, tipos aceitos e distância estimada em quilômetros até a origem da busca. Dados confidenciais de acesso (e-mail e hash de senha) jamais são exibidos. A localização geográfica do dispositivo do doador só é consultada mediante autorização expressa em tempo de execução e não é armazenada pelo sistema. A partir dos resultados, o doador pode selecionar uma cooperativa e vinculá-la diretamente à sua solicitação de coleta (RF-02). Se o serviço externo de mapas estiver indisponível, a busca textual em lista permanece plenamente operacional.

## Requisitos não funcionais

- **RNF-01 (Usabilidade e acessibilidade):** As interfaces do sistema devem apresentar navegação simples, objetiva e intuitiva, permitindo que um doador sem familiaridade prévia com ferramentas digitais consiga concluir uma solicitação de descarte sem necessidade de suporte ou treinamento.
- **RNF-02 (Mensagens orientativas do sistema):** Em caso de falha de validação, bloqueio de operação ou indisponibilidade, o sistema deve apresentar mensagens claras em linguagem acessível ao usuário, indicando a causa objetiva do impedimento e a instrução clara para sua correção.
- **RNF-03 (Desempenho de resposta):** As operações de consulta, processamento de filtros, abertura de telas e gravação de registros devem responder ao usuário em até 3 segundos em condições normais de uso e conectividade.
- **RNF-04 (Confiabilidade e rotina de backup):** O sistema deve executar cópia de segurança (backup) diária automatizada de toda a base de dados transacional e arquivos de auditoria, garantindo a integridade dos dados e procedimentos documentados de restauração em caso de desastre.
- **RNF-05 (Imutabilidade da rastreabilidade):** A base de dados de eventos históricos e etapas de ciclo de vida dos equipamentos (RF-11) deve ser estritamente aditiva (*append-only*), sendo vedada qualquer operação de exclusão física (*DELETE*) ou atualização (*UPDATE*) em registros pretéritos de rastreabilidade.
- **RNF-06 (Segurança e controle de acesso estrito):** A autenticação exige e-mail e senha com função de derivação de chave robusta. Cada usuário autenticado tem acesso apenas aos seus próprios dados operacionais, com exceção dos dados profissionais públicos de cooperativas expostos na busca (RF-20) e dos dados de contato do doador revelados à cooperativa exclusivamente após a aceitação formal da coleta (RF-03).
- **RNF-07 (Distribuição e compatibilidade responsiva):** O sistema deve operar como uma aplicação web moderna e responsiva, com renderização consistente e pleno funcionamento nos navegadores Google Chrome, Mozilla Firefox e Microsoft Edge, tanto em estações de trabalho desktop quanto em dispositivos móveis (smartphones e tablets).
- **RNF-08 (Adequação legal - PNRS e LGPD):** A plataforma deve atender rigorosamente à Política Nacional de Resíduos Sólidos (Lei nº 12.305/2010), estruturando todas as etapas de destinação em conformidade com as diretrizes ambientais, e à Lei Geral de Proteção de Dados (Lei nº 13.709/2018), coletando estritamente os dados cadastrais mínimos indispensáveis e viabilizando a inativação com anonimização de dados a pedido do titular pessoa física.
- **RNF-09 (Requisitos de ambiente e infraestrutura do cliente):** O sistema deve ser acessível e plenamente operável a partir de qualquer dispositivo com navegador web atualizado e conexão padrão com a internet, sem necessidade de instalação de plugins ou softwares locais adicionais.
- **RNF-10 (Tolerância a falhas no serviço de mapas):** O sistema deve integrar-se a provedores externos de mapas via API de forma desacoplada; na eventualidade de lentidão ou queda do serviço de mapas, todas as demais funcionalidades da aplicação devem permanecer ativas, apresentando a busca de cooperativas sob forma de listagem estruturada com endereços completos.
- **RNF-11 (Tolerância a falhas no serviço de mensageria):** O sistema deve desacoplar as notificações externas (e-mail e SMS) da transação principal; caso o provedor de envio de mensagens esteja fora do ar, o fluxo de agendamento e coleta deve ser concluído com sucesso, e os comprovantes e avisos devem permanecer disponíveis para consulta direta na plataforma web.

## Requisitos de segurança e gestão de riscos

Os requisitos de segurança estabelecem contramedidas técnicas obrigatórias para os perigos identificados no levantamento de requisitos:

- **RS-01 (Prevenção de incêndio em baterias - RF-10):** Baterias devem ser sinalizadas compulsoriamente como itens perigosos pelo sistema, exibindo alertas destacados com instruções de armazenamento seguro (isolamento e ventilação) para o doador e para os coletores na rota de transporte, mitigando risco de superaquecimento e combustão química.
- **RS-02 (Isolamento de dados pessoais de doadores - RF-03 e RF-20):** Todo dado cadastral e transacional deve ser vinculado estritamente ao identificador do usuário proprietário. O endereço completo e o contato do doador só se tornam visíveis para a cooperativa após o aceite explícito da solicitação; antes disso, apenas informações genéricas de bairro e cidade são exibidas.
- **RS-03 (Garantia de auditoria e imutabilidade - RF-11):** O histórico de rastreabilidade aceita unicamente inclusão de novas etapas, registrando o carimbo de data/hora oficial e a assinatura do usuário responsável, eliminando a possibilidade de adulteração ou perda da cadeia de custódia.
- **RS-04 (Integridade do registro de destinação final - RF-12):** A alteração de uma destinação final já registrada é bloqueada na ausência de justificativa descritiva formal, e o valor anterior é mantido como versão predecessora no histórico auditável.
- **RS-05 (Destruição segura de dados pessoais em eletrônicos - RF-08):** Antes de autorizar a destinação para reutilização ou reparo de computadores e smartphones, o sistema exige a declaração mandatória de que os dados de armazenamento do antigo usuário foram devidamente destruídos/apagados, gravando a responsabilidade técnica com data e hora.
- **RS-06 (Privacidade e minimização de dados na LGPD - RF-15):** O formulário de cadastro de pessoas físicas restringe-se estritamente aos campos indispensáveis para a coleta (nome, e-mail, telefone e endereço), vedando a solicitação de documentos sensíveis ou informações supérfluas.
- **RS-07 (Autenticidade e integridade do Selo Verde - RF-13):** O Certificado Ecológico é expedido exclusivamente para lotes com destinação final homologada, recebe código alfanumérico rastreável único, identifica o solicitante e tem seu conteúdo congelado como documento oficial imutável.
- **RS-08 (Proteção contra exposição e vazamento na busca - RF-20):** A busca pública de cooperativas restringe os dados visíveis aos estritamente institucionais e profissionais (nome, endereço, telefone, horários e tipos aceitos), suprimindo qualquer informação de credenciais de login (e-mail e senhas). A localização em tempo real do aparelho do doador não é gravada no banco de dados.

### Matriz de Avaliação de Risco

A matriz a seguir mapeia a gravidade potencial (severidade) e a probabilidade de ocorrência dos perigos operacionais com a aplicação efetiva das soluções e salvaguardas técnicas (RS-01 a RS-08):

| Probabilidade / Severidade | Catastrófico (1) | Crítico (2) | Marginal (3) | Insignificante (4) |
|---|---|---|---|---|
| **Frequente (A)** | | | | |
| **Provável (B)** | | | | |
| **Ocasional (C)** | | RS-05 | | |
| **Remoto (D)** | RS-01 | RS-02, RS-06, RS-07 | RS-03 | |
| **Improvável (E)** | | RS-04, RS-08 | | |
| **Eliminado (F)** | | | | |

*Classificação de Risco:*
- **Vermelho (Inaceitável):** Nenhum risco residual nesta faixa.
- **Amarelo (Aceitável com controle):** RS-01 (incêndio de baterias mitigado por classificação automática e avisos de rota); RS-05 (dados em aparelhos reutilizados mitigado por confirmação mandatória e auditoria).
- **Verde (Aceitável):** RS-02, RS-03, RS-04, RS-06, RS-07, RS-08 sob controles ativos de autenticação, autorização, trilha append-only e validação de permissões.

## Matriz de rastreabilidade dos requisitos funcionais

A matriz a seguir define as interdependências entre os 20 requisitos funcionais do sistema.
- **D (Depende de):** A funcionalidade da linha depende diretamente da existência e conclusão da funcionalidade da coluna para operar.
- **R (Relacionado com):** As funcionalidades compartilham informações ou regras de negócio conjuntas, mas sem dependência bloqueante.
- **Espaço em branco:** Sem relação direta.

| ID | RF01 | RF02 | RF03 | RF04 | RF05 | RF06 | RF07 | RF08 | RF09 | RF10 | RF11 | RF12 | RF13 | RF14 | RF15 | RF16 | RF17 | RF18 | RF19 | RF20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **RF-01** | — | | | | | | | R | | | | | | | D | D | | D | | |
| **RF-02** | D | — | | | | | | | | | | | | | | | | D | | R |
| **RF-03** | | D | — | | | | | | | | | | | | | | D | D | | R |
| **RF-04** | | D | D | — | R | | | | | R | | | | | | | | | | |
| **RF-05** | | | D | R | — | | | | | | | | | | | | | | | |
| **RF-06** | | | | | D | — | | | | | | | | | | | | | | |
| **RF-07** | | | | | D | | — | | | | | | | | | | | | | |
| **RF-08** | R | | | | | | D | — | | | | | | | | | | | | |
| **RF-09** | | | | | | | | D | — | | | | | | | | | | | |
| **RF-10** | D | | | R | | | | | | — | | | | | | | | | | |
| **RF-11** | D | D | | | D | | D | D | | | — | D | | | R | R | R | | R | |
| **RF-12** | | | | | | | | D | | | | — | | | | | | | | |
| **RF-13** | | | | | | | | | | | | D | — | R | | D | D | | | |
| **RF-14** | D | | | | D | | | | | | | D | R | — | | | | | | |
| **RF-15** | | | | | | | | | | | R | | | | — | R | R | | | R |
| **RF-16** | | | | | | | | | | | R | | | | R | — | R | | | R |
| **RF-17** | | | | | | | | | | | R | | | | R | R | — | | | |
| **RF-18** | | | | | | | | | | | | | | | D | D | D | — | | |
| **RF-19** | D | | | | | | | | | | R | | | | | | | D | — | |
| **RF-20** | | R | R | | | | | | | | | | | | R | R | D | D | | — |

## Fora do escopo desta versão

Para assegurar foco, viabilidade e integridade operacional na presente versão, ficam formalmente estabelecidos como fora de escopo:
1. **Integração direta com sistemas corporativos externos (ERP/CRM):** O EcoCiclo funciona como uma plataforma web autônoma e não consome nem expõe barramentos de integração com sistemas de gestão legados de empresas parceiras.
2. **Aplicativos nativos para dispositivos móveis (iOS/Android):** O acesso em smartphones e tablets ocorre exclusivamente via navegador web em layout responsivo.
3. **Mecanismos financeiros ou comercialização de materiais:** O sistema não contempla pagamento por resíduos entregues, compra e venda de peças ou intermediação de transações financeiras entre doadores e cooperativas. O foco é exclusivamente na logística reversa, conscientização ambiental e homologação de conformidade ecológica.
4. **Exclusão física definitiva de registros históricos:** Em decorrência dos requisitos de rastreabilidade ambiental e auditoria legal da PNRS, registros de usuários, solicitações, coletas e histórico de equipamentos não sofrem expurgo físico; o atendimento à LGPD dá-se por inativação e anonimização de dados pessoais identificáveis.
5. **Emissão de Selo Verde para doadores pessoa física:** O Certificado Ecológico é restrito às cooperativas parceiras e empresas que necessitam de comprovação de destinação de passivos ambientais de TI perante órgãos reguladores.
6. **Rastreamento contínuo em tempo real via GPS:** O sistema não efetua monitoramento de trajetória em tempo real de veículos de coleta nem rastreia ativamente a localização geográfica contínua dos usuários.
7. **Limitação automática de taxa de requisições (*Rate Limiting*):** Mecanismos de bloqueio por tentativas excessivas de login ou envio repetitivo de requisições não integram o escopo funcional desta versão inicial, permanecendo catalogados para tratamento na infraestrutura de segurança e deploy.

## Critérios de conclusão

O produto será considerado pronto para homologação e aceito quando os seguintes critérios forem comprovados por meio de testes automatizados e validações funcionais:
- [ ] Autocadastro e login de Doador Pessoa Física, Doador Pessoa Jurídica e Cooperativa operando com validações rigorosas (unicidade de e-mail e CNPJ, senhas protegidas e endereços completos).
- [ ] Doador consegue registrar solicitação com múltiplos equipamentos, obrigatoriedade de tipo e estimativa de peso/tempo de uso, com avisos automáticos de exclusão de dados (computadores/celulares) e perigo (baterias).
- [ ] Doador consegue agendar coleta informando data válida futura e período, com opção de vincular cooperativa específica via busca no mapa/lista, além de remarcar ou cancelar solicitações pendentes.
- [ ] Cooperativa visualiza solicitações abertas sem dados pessoais do doador, aceita uma solicitação e passa a acessar o endereço completo e telefone para atendimento.
- [ ] Cooperativa planeja e ordena rota diária de coletas aceitas com identificação explícita de materiais perigosos no trajeto.
- [ ] Cooperativa confirma a coleta presencial discriminando equipamentos recolhidos e pendentes, gerando automaticamente o comprovante imutável com número único e envio ao doador.
- [ ] Cooperativa realiza triagem técnica individual com resultados válidos e confirma destinações coerentes com a sugestão do sistema.
- [ ] Confirmação mandatória de remoção de dados pessoais registrada com data e responsável antes de autorizar reutilização ou conserto de celulares e computadores.
- [ ] Registro de materiais e pesos segregados em desmontagens vinculado ao equipamento original.
- [ ] Homologação de destinação final finalizada com justificativa obrigatória em caso de alteração e encerramento de ciclo do item.
- [ ] Trilha de rastreabilidade cronológica gerada e exibida sem falhas para cada equipamento, imune a alterações ou exclusões retroativas.
- [ ] Emissão do Certificado Ecológico (Selo Verde) com código verificador único para empresas e cooperativas elegíveis com equipamentos finalizados.
- [ ] Dashboards mensais apresentando corretamente totais agregados e métricas segmentadas por usuário.
- [ ] Busca de cooperativas por localização e tipos aceitos funcionando de forma integrada em mapa e lista textual, com resiliência a falhas do serviço de mapas.

## Referências

- **BRASIL.** *Lei nº 12.305, de 2 de agosto de 2010.* Institui a Política Nacional de Resíduos Sólidos (PNRS).
- **BRASIL.** *Lei nº 13.709, de 14 de agosto de 2018.* Lei Geral de Proteção de Dados Pessoais (LGPD).
- **CESMAC.** *Documento de Requisitos – Sistema de Reciclagem de Eletrônicos (v1.2).* Curso de Sistemas de Informação, Disciplina de Engenharia de Software. Alunos: João Gabriel Cavalcante de Oliveira Santos e Thiago Minervino Pereira dos Santos de Araújo. Orientador: Prof. Mozart de Melo, Novembro de 2026.
- **CESMAC.** *Ata de Reunião – Entrevista de Levantamento de Requisitos do Sistema de Reciclagem de Eletrônicos.* Campus II, 15 de outubro de 2026.
