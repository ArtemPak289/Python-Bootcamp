-- =============================================================================
-- Exercise 03: ANSI-SPARC in Action (External Level Views)
-- Virtual tables (VIEWs) for each weather parameter combining
-- operational and historical data:
-- Columns: [ "Город", "Дата", "<Parameter Name>" ]
-- Automatic view creation using dynamic SQL and scheduling/trigger automation.
-- =============================================================================

-- Dynamic procedure to create or replace a view for a given attribute ID
CREATE OR REPLACE PROCEDURE create_weather_view_for_attribute(param_attr_id integer)
LANGUAGE plpgsql AS $$
DECLARE
    attr_rec RECORD;
    v_slug text;
    v_clean_name text;
    v_quoted_name text;
    sql_stmt text;
BEGIN
    SELECT * INTO attr_rec FROM attribute WHERE id = param_attr_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Attribute with ID % does not exist', param_attr_id;
    END IF;

    -- Standardized clean snake_case identifier (e.g., 'v_temperature_2m')
    v_slug := lower(regexp_replace(attr_rec.name, '[^a-zA-Z0-9]+', '_', 'g'));
    v_slug := regexp_replace(v_slug, '_+', '_', 'g');
    v_slug := trim(both '_' from v_slug);
    v_slug := replace(v_slug, '_2_m', '_2m');
    v_slug := replace(v_slug, '_10_m', '_10m');

    -- Safe fallback when attribute name contains only non-ASCII / punctuation characters
    IF v_slug IS NULL OR v_slug = '' THEN
        v_slug := 'attr_' || attr_rec.id;
    END IF;

    v_clean_name := 'v_' || v_slug;
    v_quoted_name := 'v_' || attr_rec.name;

    -- 1. Create standard view (no redundant ORDER BY inside view definition)
    sql_stmt := format('
        CREATE OR REPLACE VIEW %I AS
        SELECT
            c.name AS "Город",
            w.ts_date AS "Дата",
            w.value AS %I
        FROM (
            SELECT ts_date, city_id, attribute_id, value FROM weather_attribute
            UNION ALL
            SELECT ts_date, city_id, attribute_id, value FROM weather_attribute_history
        ) w
        JOIN city c ON c.id = w.city_id
        JOIN attribute a ON a.id = w.attribute_id
        WHERE a.id = %s;
    ', v_clean_name, attr_rec.name, param_attr_id);
    EXECUTE sql_stmt;

    -- 2. Create quoted view matching attribute name verbatim (if distinct from clean name)
    IF v_quoted_name <> v_clean_name THEN
        sql_stmt := format('
            CREATE OR REPLACE VIEW %I AS
            SELECT
                c.name AS "Город",
                w.ts_date AS "Дата",
                w.value AS %I
            FROM (
                SELECT ts_date, city_id, attribute_id, value FROM weather_attribute
                UNION ALL
                SELECT ts_date, city_id, attribute_id, value FROM weather_attribute_history
            ) w
            JOIN city c ON c.id = w.city_id
            JOIN attribute a ON a.id = w.attribute_id
            WHERE a.id = %s;
        ', v_quoted_name, attr_rec.name, param_attr_id);
        EXECUTE sql_stmt;
    END IF;

    RAISE NOTICE 'Created views % and % for attribute "%"', v_clean_name, v_quoted_name, attr_rec.name;
END;
$$;

-- Procedure to synchronize views for all attributes registered in the attribute table
CREATE OR REPLACE PROCEDURE sync_all_weather_views()
LANGUAGE plpgsql AS $$
DECLARE
    attr RECORD;
BEGIN
    FOR attr IN SELECT id, name FROM attribute ORDER BY id LOOP
        CALL create_weather_view_for_attribute(attr.id);
    END LOOP;
END;
$$;

-- Trigger to automatically create a view whenever a new attribute is inserted
CREATE OR REPLACE FUNCTION trg_fn_auto_create_attribute_view()
RETURNS TRIGGER AS $$
BEGIN
    CALL create_weather_view_for_attribute(NEW.id);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_auto_create_view_on_attribute ON attribute;
CREATE TRIGGER trg_auto_create_view_on_attribute
AFTER INSERT ON attribute
FOR EACH ROW
EXECUTE FUNCTION trg_fn_auto_create_attribute_view();

-- Synchronize/create initial views for all current weather attributes
CALL sync_all_weather_views();
