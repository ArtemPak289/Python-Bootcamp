-- =============================================================================
-- Exercise 05: Audit Logging via PL/pgSQL Triggers
-- Captures INSERT, UPDATE, and DELETE modifications on master tables
-- (city and attribute) and records historical state in audit_log.
-- Binary coat_of_arms payload is stripped from JSONB snapshots.
-- =============================================================================

DROP TABLE IF EXISTS audit_log CASCADE;

-- 1. Table for storing audit event records
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    table_name text NOT NULL,
    operation text NOT NULL, -- 'INSERT', 'UPDATE', 'DELETE'
    old_data jsonb,
    new_data jsonb,
    changed_by text DEFAULT current_user,
    changed_at timestamptz DEFAULT now()
);

-- 2. Trigger function to record changes (excluding large bytea coat_of_arms)
CREATE OR REPLACE FUNCTION fn_audit_log()
RETURNS TRIGGER AS $$
BEGIN
    IF (TG_OP = 'INSERT') THEN
        INSERT INTO audit_log (table_name, operation, old_data, new_data, changed_by, changed_at)
        VALUES (TG_TABLE_NAME, TG_OP, NULL, to_jsonb(NEW) - 'coat_of_arms', current_user, now());
        RETURN NEW;
    ELSIF (TG_OP = 'UPDATE') THEN
        INSERT INTO audit_log (table_name, operation, old_data, new_data, changed_by, changed_at)
        VALUES (
            TG_TABLE_NAME,
            TG_OP,
            to_jsonb(OLD) - 'coat_of_arms',
            to_jsonb(NEW) - 'coat_of_arms',
            current_user,
            now()
        );
        RETURN NEW;
    ELSIF (TG_OP = 'DELETE') THEN
        INSERT INTO audit_log (table_name, operation, old_data, new_data, changed_by, changed_at)
        VALUES (TG_TABLE_NAME, TG_OP, to_jsonb(OLD) - 'coat_of_arms', NULL, current_user, now());
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- 3. Triggers on city and attribute tables
DROP TRIGGER IF EXISTS trg_audit_city ON city;
CREATE TRIGGER trg_audit_city
AFTER INSERT OR UPDATE OR DELETE ON city
FOR EACH ROW EXECUTE FUNCTION fn_audit_log();

DROP TRIGGER IF EXISTS trg_audit_attribute ON attribute;
CREATE TRIGGER trg_audit_attribute
AFTER INSERT OR UPDATE OR DELETE ON attribute
FOR EACH ROW EXECUTE FUNCTION fn_audit_log();
