-- =============================================================================
-- Exercise 02: Data Lifecycle Management (Retention Policy)
-- Retention Policy = 30 minutes.
-- Weather data older than 30 minutes is migrated to weather_attribute_history.
-- History table is partitioned by RANGE with 1-day step.
-- =============================================================================

DROP TABLE IF EXISTS weather_attribute_history CASCADE;

-- 1. Historical partitioned table (identical schema to weather_attribute)
CREATE TABLE weather_attribute_history (
    ts_date timestamptz NOT NULL,
    city_id integer NOT NULL,
    attribute_id integer NOT NULL,
    value numeric NOT NULL DEFAULT 0
) PARTITION BY RANGE (ts_date);

CREATE UNIQUE INDEX weather_attribute_history_unique
    ON weather_attribute_history (city_id, attribute_id, ts_date);

ALTER TABLE weather_attribute_history
    ADD CONSTRAINT fk_history_city
    FOREIGN KEY (city_id) REFERENCES city(id) ON DELETE CASCADE;

ALTER TABLE weather_attribute_history
    ADD CONSTRAINT fk_history_attribute
    FOREIGN KEY (attribute_id) REFERENCES attribute(id) ON DELETE CASCADE;

-- Default partition for historical table
CREATE TABLE IF NOT EXISTS weather_attribute_history_default
    PARTITION OF weather_attribute_history DEFAULT;


-- 2. Proactive partition creation covering past and future UTC days
-- Avoids unsafe DDL inside BEFORE INSERT row triggers.
CREATE OR REPLACE FUNCTION proactive_create_history_partitions(
    days_ahead integer DEFAULT 7,
    days_past integer DEFAULT 7
)
RETURNS void AS $$
DECLARE
    target_d date;
    part_name text;
    start_ts text;
    end_ts text;
    i integer;
BEGIN
    FOR i IN (-days_past)..days_ahead LOOP
        target_d := (CURRENT_TIMESTAMP AT TIME ZONE 'UTC')::date + i;
        part_name := 'weather_attribute_history_y' || to_char(target_d, 'YYYY_MM_DD');
        start_ts := to_char(target_d, 'YYYY-MM-DD 00:00:00+00');
        end_ts := to_char(target_d + 1, 'YYYY-MM-DD 00:00:00+00');

        IF NOT EXISTS (
            SELECT 1 FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = current_schema()
              AND c.relname = part_name
        ) THEN
            EXECUTE format(
                'CREATE TABLE IF NOT EXISTS %I PARTITION OF weather_attribute_history FOR VALUES FROM (%L) TO (%L);',
                part_name, start_ts, end_ts
            );
            RAISE NOTICE 'Created history partition %', part_name;
        END IF;
    END LOOP;
END;
$$ LANGUAGE plpgsql;


-- 3. Function and Procedure to move data older than retention_minutes
CREATE OR REPLACE FUNCTION archive_weather_data(retention_minutes integer DEFAULT 30)
RETURNS integer AS $$
DECLARE
    rows_moved integer := 0;
BEGIN
    -- Ensure past and upcoming UTC daily partitions exist BEFORE inserting rows
    PERFORM proactive_create_history_partitions(7, 7);

    WITH moved AS (
        DELETE FROM weather_attribute
        WHERE ts_date < NOW() - (retention_minutes || ' minutes')::interval
        RETURNING ts_date, city_id, attribute_id, value
    )
    INSERT INTO weather_attribute_history (ts_date, city_id, attribute_id, value)
    SELECT ts_date, city_id, attribute_id, value FROM moved
    ON CONFLICT (city_id, attribute_id, ts_date) DO UPDATE
    SET value = EXCLUDED.value;

    GET DIAGNOSTICS rows_moved = ROW_COUNT;
    RETURN rows_moved;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE PROCEDURE sp_archive_weather_data(retention_minutes integer DEFAULT 30)
LANGUAGE plpgsql AS $$
BEGIN
    PERFORM archive_weather_data(retention_minutes);
END;
$$;

-- Initialize proactive partitions for past and upcoming week
SELECT proactive_create_history_partitions(7, 7);

-- =============================================================================
-- Scheduled Automation Configuration (cron instructions):
--
-- 1. Run retention data migration every 5 minutes via cron:
-- */5 * * * * psql -d pangolin_db -c "CALL sp_archive_weather_data(30);" >> /var/log/weather_retention.log 2>&1
--
-- 2. Run proactive partition creation daily at midnight:
-- 0 0 * * * psql -d pangolin_db -c "SELECT proactive_create_history_partitions(7, 7);" >> /var/log/weather_partitions.log 2>&1
--
-- If pg_cron extension is enabled:
-- SELECT cron.schedule('archive-retention', '*/5 * * * *', 'CALL sp_archive_weather_data(30);');
-- SELECT cron.schedule('create-partitions', '0 0 * * *', 'SELECT proactive_create_history_partitions(7, 7);');
-- =============================================================================
