-- =====================================================================
-- 03_indice.sql  |  EcoCiclo  |  Campo indexado
-- As cooperativas listam as solicitações abertas (status AGENDADA) por
-- data de agendamento. O índice composto acelera essa consulta.
-- =====================================================================

CREATE INDEX idx_solicitacao_status_agendamento
    ON solicitacoes_solicitacaodescarte (status, data_agendamento);

-- Exemplo de consulta que usa o índice:
-- EXPLAIN SELECT id, data_agendamento
--   FROM solicitacoes_solicitacaodescarte
--  WHERE status = 'AGENDADA' AND data_agendamento >= CURRENT_DATE;
