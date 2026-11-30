# Documento de Requisitos - Sistema de Reciclagem de Eletrônicos (EcoCiclo)

## Requisitos Funcionais

### RF001 - Solicitação de descarte
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Doador
- **Descrição:** O doador solicita o descarte de um ou mais equipamentos eletrônicos e informa o tipo de cada um (celular, computador, televisão, eletrodoméstico, cabo ou bateria), gerando código único e alertas de dados/bateria.
- **Requisitos Relacionados:**
  - Depende de (D): RF015, RF016, RF018
  - Relacionado com (R): RF008

---

### RF002 - Agendamento da coleta
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Doador
- **Descrição:** O doador escolhe o dia e o período da coleta, confirma o endereço de recolhimento e pode optar por selecionar uma cooperativa específica.
- **Requisitos Relacionados:**
  - Depende de (D): RF001, RF018
  - Relacionado com (R): RF020

---

### RF003 - Atendimento das solicitações
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa
- **Descrição:** A cooperativa visualiza as solicitações abertas (ou direcionadas a ela) e escolhe quais vai aceitar para atendimento, liberando o endereço completo após o aceite.
- **Requisitos Relacionados:**
  - Depende de (D): RF002, RF017, RF018
  - Relacionado com (R): RF020

---

### RF004 - Rotas de coleta
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa
- **Descrição:** A cooperativa monta a rota de coleta do dia com as solicitações que aceitou, definindo a ordem das paradas e recebendo alertas caso haja itens perigosos.
- **Requisitos Relacionados:**
  - Depende de (D): RF002, RF003
  - Relacionado com (R): RF005, RF010

---

### RF005 - Confirmação da coleta
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa
- **Descrição:** A cooperativa confirma no sistema o recolhimento dos equipamentos no endereço do doador, registrando motivo caso algum item não seja recolhido.
- **Requisitos Relacionados:**
  - Depende de (D): RF003
  - Relacionado com (R): RF004

---

### RF006 - Comprovante de coleta
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Sistema (envia ao doador)
- **Descrição:** Após a confirmação da coleta, o sistema gera automaticamente um comprovante imutável de entrega e recolhimento e o envia ao doador por e-mail, SMS ou plataforma.
- **Requisitos Relacionados:**
  - Depende de (D): RF005
  - Relacionado com (R): Nenhum direto

---

### RF007 - Avaliação dos equipamentos
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa
- **Descrição:** Depois da coleta, a cooperativa analisa cada equipamento e define se ele será reutilizado, reparado, reciclado ou se terá descarte adequado.
- **Requisitos Relacionados:**
  - Depende de (D): RF005
  - Relacionado com (R): Nenhum direto

---

### RF008 - Definição da destinação
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa (o sistema sugere)
- **Descrição:** O sistema sugere uma destinação compatível com a avaliação e a cooperativa confirma, exigindo confirmação de apagamento de dados para celulares e computadores.
- **Requisitos Relacionados:**
  - Depende de (D): RF007
  - Relacionado com (R): RF001

---

### RF009 - Separação de materiais
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Importante
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa
- **Descrição:** A cooperativa registra os materiais separados de um equipamento desmontado (metais, plásticos, placas, vidro) vinculados ao item de origem.
- **Requisitos Relacionados:**
  - Depende de (D): RF008
  - Relacionado com (R): Nenhum direto

---

### RF010 - Materiais que exigem cuidados especiais
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Sistema (alerta ao doador e à cooperativa)
- **Descrição:** Identifica componentes perigosos (como baterias) e exibe alertas de armazenamento e transporte tanto para o doador na solicitação quanto para a cooperativa na rota.
- **Requisitos Relacionados:**
  - Depende de (D): RF001
  - Relacionado com (R): RF004

---

### RF011 - Rastreabilidade
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Sistema (doador e cooperativa consultam)
- **Descrição:** Permite acompanhar o histórico cronológico e imutável do equipamento, desde a solicitação de descarte até a destinação final.
- **Requisitos Relacionados:**
  - Depende de (D): RF001, RF002, RF005, RF007, RF008, RF012
  - Relacionado com (R): RF015, RF016, RF017, RF019

---

### RF012 - Registro da destinação final
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa
- **Descrição:** A cooperativa registra o destino final efetivo do equipamento (reutilizado, reparado, desmontado, reciclado ou descartado), exigindo justificativa em caso de alteração.
- **Requisitos Relacionados:**
  - Depende de (D): RF008
  - Relacionado com (R): Nenhum direto

---

### RF013 - Certificado Ecológico (Selo Verde)
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Importante
- **Responsável:** Thiago Minervino
- **Quem usa:** Sistema (emite para empresa ou cooperativa)
- **Descrição:** Emite certificado ecológico com código único para empresas e cooperativas parceiras, atestando a destinação final correta dos equipamentos em um período.
- **Requisitos Relacionados:**
  - Depende de (D): RF012, RF016, RF017
  - Relacionado com (R): RF014

---

### RF014 - Dashboards mensais
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Importante
- **Responsável:** João Gabriel
- **Quem usa:** Doador e cooperativa
- **Descrição:** Exibe relatórios mensais com indicadores do volume descartado (para doadores) ou recolhido e destinado (para cooperativas).
- **Requisitos Relacionados:**
  - Depende de (D): RF001, RF005, RF012
  - Relacionado com (R): RF013

---

### RF015 - Cadastro do doador pessoa física
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Doador (pessoa física)
- **Descrição:** Permite que pessoas físicas se cadastrem informando nome, e-mail, senha, telefone e endereço completo (com preenchimento via CEP), respeitando a LGPD.
- **Requisitos Relacionados:**
  - Depende de (D): Nenhum direto
  - Relacionado com (R): RF011, RF016, RF017, RF020

---

### RF016 - Cadastro do doador pessoa jurídica
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Doador (pessoa jurídica)
- **Descrição:** Permite que empresas se cadastrem informando nome, CNPJ validado, endereço completo, telefone, e-mail e senha.
- **Requisitos Relacionados:**
  - Depende de (D): Nenhum direto
  - Relacionado com (R): RF011, RF015, RF017, RF020

---

### RF017 - Cadastro da cooperativa
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Quem usa:** Cooperativa
- **Descrição:** Permite que cooperativas se cadastrem com CNPJ, endereço completo (gerando posição no mapa), telefone, horário de atendimento, tipos de equipamentos aceitos e dados de acesso.
- **Requisitos Relacionados:**
  - Depende de (D): Nenhum direto
  - Relacionado com (R): RF011, RF015, RF016

---

### RF018 - Acesso ao sistema
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Quem usa:** Doador e cooperativa
- **Descrição:** Controla a autenticação de todos os usuários via e-mail e senha, restringindo o acesso às funções e dados do respectivo perfil.
- **Requisitos Relacionados:**
  - Depende de (D): RF015, RF016, RF017
  - Relacionado com (R): Nenhum direto

---

### RF019 - Pesquisa de solicitações e equipamentos
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Desejável
- **Responsável:** Thiago Minervino
- **Quem usa:** Doador e cooperativa
- **Descrição:** Permite que o usuário pesquise suas próprias solicitações e equipamentos filtrando por código, tipo, status ou período.
- **Requisitos Relacionados:**
  - Depende de (D): RF001, RF018
  - Relacionado com (R): RF011

---

### RF020 - Busca de cooperativas e mapa
[]Marque se estiver em andamento
[]Marque se estiver pronto
- **Prioridade:** Importante
- **Responsável:** João Gabriel
- **Quem usa:** Doador
- **Descrição:** Permite ao doador buscar cooperativas por cidade, bairro, CEP ou tipo aceito, visualizando os resultados em lista e no mapa para escolher quem atenderá sua coleta.
- **Requisitos Relacionados:**
  - Depende de (D): RF017, RF018
  - Relacionado com (R): RF002, RF003, RF015, RF016


-------
-------


## Requisitos Não Funcionais

### NF001 - Usabilidade (Facilidade de uso)
- **Categoria:** Usabilidade
- **Prioridade:** Importante
- **Responsável:** João Gabriel
- **Descrição:** As telas do sistema devem ser simples e fáceis de usar, permitindo que até mesmo um doador sem experiência com computador consiga fazer uma solicitação de descarte sem ajuda.
- **Requisitos Relacionados:** RF001, NF002

---

### NF002 - Usabilidade (Mensagens claras)
- **Categoria:** Usabilidade
- **Prioridade:** Importante
- **Responsável:** João Gabriel
- **Descrição:** Quando uma ação não puder ser realizada, o sistema deve exibir mensagens claras explicando o motivo e o que o usuário deve fazer.
- **Requisitos Relacionados:** RF018, NF001

---

### NF003 - Desempenho
- **Categoria:** Desempenho
- **Prioridade:** Importante
- **Responsável:** Thiago Minervino
- **Descrição:** As consultas e os registros no sistema devem responder em até 3 segundos em condições de uso normal.
- **Requisitos Relacionados:** RF014, RF019, RF020

---

### NF004 - Confiabilidade (Backup diário)
- **Categoria:** Confiabilidade
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Descrição:** O sistema deve realizar uma cópia de segurança (backup) diária dos dados para evitar perda de informações e permitir a restauração.
- **Requisitos Relacionados:** NF005

---

### NF005 - Confiabilidade (Imutabilidade do histórico)
- **Categoria:** Confiabilidade
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Descrição:** O histórico dos equipamentos não pode ser apagado, podendo apenas ser complementado com novos registros.
- **Requisitos Relacionados:** RF011, RF012, RS003, RS004

---

### NF006 - Segurança (Controle de acesso e visibilidade)
- **Categoria:** Segurança
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Descrição:** O acesso exige e-mail e senha. Cada usuário visualiza apenas os seus próprios dados e os dados liberados especificamente para o seu perfil.
- **Requisitos Relacionados:** RF003, RF015, RF016, RF017, RF018, RF020, RS002

---

### NF007 - Distribuição (Compatibilidade web e mobile)
- **Categoria:** Distribuição
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Descrição:** O sistema deve ser uma aplicação web responsiva e funcionar nos principais navegadores (Chrome, Firefox e Edge), tanto em computador quanto em celular.
- **Requisitos Relacionados:** NF009

---

### NF008 - Adequação a padrões (PNRS e LGPD)
- **Categoria:** Adequação a padrões
- **Prioridade:** Essencial
- **Responsável:** João Gabriel
- **Descrição:** O sistema deve seguir a Política Nacional de Resíduos Sólidos (Lei nº 12.305/2010) e a LGPD (Lei nº 13.709/2018), coletando apenas os dados pessoais estritamente necessários.
- **Requisitos Relacionados:** RF008, RF012, RF015, RS006

---

### NF009 - Hardware e software
- **Categoria:** Hardware e software
- **Prioridade:** Essencial
- **Responsável:** Thiago Minervino
- **Descrição:** O sistema deve rodar em computador ou celular que possua navegador atualizado e acesso à internet.
- **Requisitos Relacionados:** NF007

---

### NF010 - Integração (Serviço de mapas)
- **Categoria:** Integração
- **Prioridade:** Importante
- **Responsável:** Thiago Minervino
- **Descrição:** Utiliza serviço de mapas para localizar cooperativas; caso o mapa fique fora do ar, o restante do sistema continua operando e a busca exibe a lista com os endereços.
- **Requisitos Relacionados:** RF017, RF020

---

### NF011 - Integração (Envio de e-mail e SMS)
- **Categoria:** Integração
- **Prioridade:** Importante
- **Responsável:** João Gabriel
- **Descrição:** Utiliza serviços de e-mail e SMS para envio de comprovantes e avisos; caso fiquem indisponíveis, o restante do sistema e o acompanhamento na plataforma continuam funcionando.
- **Requisitos Relacionados:** RF002, RF003, RF006, RF011


-------
-------


## Requisitos de Segurança

### RS001 - Risco de incêndio com baterias
- **Risco / Severidade:** Provável / Crítico (Indesejável)
- **Responsável:** João Gabriel
- **Descrição:** Bateria danificada guardada ou transportada com outros itens pode superaquecer e causar incêndio.
- **Solução:** Marcar baterias automaticamente como item perigoso e exibir alerta de armazenamento/transporte separado e ventilado para doador e cooperativa.
- **Requisitos Relacionados:** RF001, RF004, RF010

---

### RS002 - Exposição indevida de dados de usuários
- **Risco / Severidade:** Ocasional / Crítico (Aceitável com controle)
- **Responsável:** João Gabriel
- **Descrição:** Cooperativa visualizar dados de doadores que não atende ou usuário acessar/alterar dados de terceiros.
- **Solução:** Vincular cada dado ao seu dono, restringir visibilidade por perfil e liberar endereço/contato completo do doador somente após o aceite da coleta.
- **Requisitos Relacionados:** RF003, RF018, RF020, NF006

---

### RS003 - Perda de rastreabilidade por exclusão de histórico
- **Risco / Severidade:** Remoto / Crítico (Aceitável)
- **Responsável:** Thiago Minervino
- **Descrição:** Possibilidade de apagar ou alterar registros do histórico do equipamento, comprometendo a auditoria.
- **Solução:** Permitir apenas a inclusão de novos registros (sem opção de edição ou exclusão) e gravar autor e data/hora de cada registro.
- **Requisitos Relacionados:** RF011, NF005

---

### RS004 - Alteração sem controle da destinação final
- **Risco / Severidade:** Improvável / Marginal (Aceitável)
- **Responsável:** Thiago Minervino
- **Descrição:** Destinação final do equipamento ser alterada sem rastreio, ocultando o destino real do resíduo.
- **Solução:** Exigir justificativa obrigatória para qualquer alteração e manter o registro anterior visível no histórico.
- **Requisitos Relacionados:** RF011, RF012, NF005

---

### RS005 - Reutilização de aparelhos com dados pessoais
- **Risco / Severidade:** Ocasional / Catastrófico (Indesejável)
- **Responsável:** Thiago Minervino
- **Descrição:** Celulares e computadores serem reutilizados ou reparados contendo dados pessoais do antigo proprietário.
- **Solução:** Alertar o doador na solicitação para apagar os dados e exigir confirmação obrigatória ("os dados foram apagados?") com registro de responsável e data antes da destinação.
- **Requisitos Relacionados:** RF001, RF008

---

### RS006 - Coleta excessiva de dados (LGPD)
- **Risco / Severidade:** Ocasional / Crítico (Aceitável com controle)
- **Responsável:** João Gabriel
- **Descrição:** Solicitar dados desnecessários no cadastro de pessoa física, aumentando risco de vazamento e violando a LGPD.
- **Solução:** Coletar apenas nome, e-mail, senha, telefone e endereço, armazenar a senha de forma protegida (criptografada/hash) e restringir o uso ao funcionamento do sistema.
- **Requisitos Relacionados:** RF015, RF018, NF008

---

### RS007 - Emissão falsa de Certificado Ecológico (Selo Verde)
- **Risco / Severidade:** Ocasional / Crítico (Aceitável com controle)
- **Responsável:** Thiago Minervino
- **Descrição:** Emissão de Selo Verde para equipamentos que ainda não tiveram destinação final comprovada.
- **Solução:** Contabilizar apenas equipamentos com destinação final registrada, registrar solicitante e data e impedir alteração do certificado após emitido.
- **Requisitos Relacionados:** RF012, RF013

---

### RS008 - Exposição de credenciais ou geolocalização na busca
- **Risco / Severidade:** Improvável / Marginal (Aceitável)
- **Responsável:** João Gabriel
- **Descrição:** A busca exibir e-mail de acesso/senha da cooperativa ou armazenar a localização GPS do doador.
- **Solução:** Exibir apenas dados públicos profissionais da cooperativa e usar a localização do aparelho do doador apenas sob permissão, sem armazená-la.
- **Requisitos Relacionados:** RF017, RF020, NF006