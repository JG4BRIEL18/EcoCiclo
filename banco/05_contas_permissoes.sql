-- =====================================================================
-- 05_contas_permissoes.sql  |  EcoCiclo  |  Contas e permissões
-- Execute conectado ao banco do EcoCiclo, com um superusuário.
-- Perfis (grupos):  grp_ecociclo_app | grp_ecociclo_leitura | grp_ecociclo_admin
-- Contas (login):   app_ecociclo | analista_ecociclo | admin_ecociclo
-- TROQUE AS SENHAS antes de usar fora de um ambiente de estudo.
-- =====================================================================

-- 1) Perfis (roles sem login) -----------------------------------------
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'grp_ecociclo_app')     THEN CREATE ROLE grp_ecociclo_app     NOLOGIN; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'grp_ecociclo_leitura') THEN CREATE ROLE grp_ecociclo_leitura NOLOGIN; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'grp_ecociclo_admin')   THEN CREATE ROLE grp_ecociclo_admin   NOLOGIN; END IF;
END $$;

-- 2) Contas de acesso ---------------------------------------------------
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_ecociclo')      THEN CREATE ROLE app_ecociclo      LOGIN PASSWORD 'TroqueApp#2026'; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'analista_ecociclo') THEN CREATE ROLE analista_ecociclo LOGIN PASSWORD 'TroqueAnalista#2026'; END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'admin_ecociclo')    THEN CREATE ROLE admin_ecociclo    LOGIN PASSWORD 'TroqueAdmin#2026'; END IF;
END $$;

GRANT grp_ecociclo_app     TO app_ecociclo;
GRANT grp_ecociclo_leitura TO analista_ecociclo;
GRANT grp_ecociclo_admin   TO admin_ecociclo;

-- 3) Ninguém além dos perfis acessa a estrutura --------------------------
REVOKE ALL ON ALL TABLES    IN SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC;

DO $$
BEGIN
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO grp_ecociclo_app, grp_ecociclo_leitura, grp_ecociclo_admin',
                   current_database());
END $$;

GRANT USAGE ON SCHEMA public TO grp_ecociclo_app, grp_ecociclo_leitura, grp_ecociclo_admin;

-- 4) Aplicação: lê e grava os dados do sistema ---------------------------
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO grp_ecociclo_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO grp_ecociclo_app;
-- O comprovante é documento emitido: a aplicação só consulta e insere.
REVOKE UPDATE, DELETE ON coletas_comprovantecoleta FROM grp_ecociclo_app;

-- 5) Leitura (relatórios): apenas a view, sem acesso às tabelas ----------
GRANT SELECT ON vw_coletas_confirmadas TO grp_ecociclo_leitura;

-- 6) Administração: controle total ---------------------------------------
GRANT ALL PRIVILEGES ON ALL TABLES    IN SCHEMA public TO grp_ecociclo_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO grp_ecociclo_admin;
