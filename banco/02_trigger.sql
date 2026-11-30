-- =====================================================================
-- 02_trigger.sql  |  EcoCiclo  |  Trigger
-- Regra de negócio: o comprovante de coleta é um documento emitido e
-- NÃO pode ser alterado nem apagado depois de gerado (imutabilidade).
-- =====================================================================

CREATE OR REPLACE FUNCTION fn_bloquear_alteracao_comprovante()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Comprovante % é imutável: operação % não permitida.',
        OLD.numero_comprovante, TG_OP
        USING ERRCODE = 'restrict_violation';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_comprovante_imutavel
    BEFORE UPDATE OR DELETE ON coletas_comprovantecoleta
    FOR EACH ROW
    EXECUTE FUNCTION fn_bloquear_alteracao_comprovante();
