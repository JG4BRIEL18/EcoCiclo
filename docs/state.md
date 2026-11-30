# Estado atual

Atualizado em: 2026-11-19

Este arquivo guarda apenas o que não está em outro lugar. Mantenha-o com cerca de 30 linhas e retire o que estiver resolvido. O status de cada documento fica no próprio documento, e o histórico fica no Git.

## Em andamento

- Limpeza da documentação herdada do projeto de exemplo (ADRs, arquitetura e state).

## Estado do código

- Apps `contas`, `cooperativas`, `solicitacoes` e `coletas` implementados, com 28 testes automatizados passando.
- Specs 0001, 0002 e 0003 estão implementadas. A Spec 0004 tem código (aceite, rotas, confirmação e comprovante), mas o status no documento ainda está como "Proposto".
- Specs 0005 e 0006 (triagem, destinação, rastreabilidade, certificados e dashboards) não têm código. Falta decidir se entram nesta entrega.

## Próximos passos

- Decidir o escopo das Specs 0005 e 0006 e atualizar o status de cada spec.
- Escrever os testes do app `coletas` (`coletas/tests.py` está vazio).
- Criar o teste de arquitetura (toda view herda de `View`), citado na ADR 0001.
- Criar a pasta `banco/` com os scripts SQL da entrega (ADR 0004).
- Renomear `docs/PRD.md` para `docs/prd.md` e ajustar os links das specs.

## Pendências

- O login ignora o parâmetro `next` e sempre redireciona para o perfil.
- O Admin de `solicitacoes`, `coletas` e `cooperativas` não tem models registrados.
- Os tipos de equipamento aceitos pela cooperativa ficam num campo JSON, sem integridade referencial.
- Antes de um deploy real: tirar `DEBUG = True`, preencher `ALLOWED_HOSTS`, configurar `LOGGING` e resolver os avisos de `check --deploy`.
- Os e-mails do sistema saem pelo console, sem envio real.