-- =====================================================================
-- 04_view.sql  |  EcoCiclo  |  View
-- Resumo de cada coleta confirmada: comprovante, cooperativa, município,
-- quantidade e peso dos equipamentos e se há item perigoso (bateria).
-- Não expõe dados pessoais do doador (e-mail, telefone).
-- =====================================================================

CREATE OR REPLACE VIEW vw_coletas_confirmadas AS
SELECT
    cp.numero_comprovante,
    cp.data_emissao,
    cc.data_hora_coleta,
    pc.razao_social                         AS cooperativa,
    u.tipo                                  AS tipo_doador,
    en.municipio,
    en.estado,
    eq.qtd_equipamentos,
    COALESCE(eq.peso_total_kg, 0)           AS peso_total_estimado_kg,
    COALESCE(eq.tem_item_perigoso, FALSE)   AS tem_item_perigoso
FROM coletas_confirmacaocoleta cc
JOIN solicitacoes_solicitacaodescarte s ON s.id  = cc.solicitacao_id
JOIN contas_perfilcooperativa pc        ON pc.id = cc.cooperativa_id
JOIN contas_usuario u                   ON u.id  = s.doador_id
JOIN contas_endereco en                 ON en.id = s.endereco_coleta_id
LEFT JOIN coletas_comprovantecoleta cp  ON cp.confirmacao_id = cc.id
LEFT JOIN LATERAL (
    SELECT COUNT(*)                      AS qtd_equipamentos,
           SUM(e.peso_estimado)          AS peso_total_kg,
           BOOL_OR(e.exige_cuidado_especial) AS tem_item_perigoso
      FROM solicitacoes_equipamento e
     WHERE e.solicitacao_id = s.id
) eq ON TRUE;
