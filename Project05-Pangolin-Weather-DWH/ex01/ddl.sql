-- =============================================================================
-- Exercise 01: Operational Data Model (EAV)
-- Hybrid Entity-Attribute-Value model for weather time-series.
-- Partitioned by RANGE on ts_date with 1-day step.
-- =============================================================================

DROP TABLE IF EXISTS weather_attribute CASCADE;
DROP TABLE IF EXISTS attribute CASCADE;

-- Attribute catalog for weather metrics (EAV Model)
CREATE TABLE attribute (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

-- Fact table for operational weather time-series
CREATE TABLE weather_attribute (
    ts_date timestamptz NOT NULL,
    city_id integer NOT NULL,
    attribute_id integer NOT NULL,
    value numeric NOT NULL DEFAULT 0
) PARTITION BY RANGE (ts_date);

-- Composite unique index including partition key
CREATE UNIQUE INDEX weather_attribute_unique
    ON weather_attribute (city_id, attribute_id, ts_date);

-- Foreign key constraints for referential integrity
ALTER TABLE weather_attribute
    ADD CONSTRAINT fk_weather_city
    FOREIGN KEY (city_id) REFERENCES city(id) ON DELETE CASCADE;

ALTER TABLE weather_attribute
    ADD CONSTRAINT fk_weather_attribute
    FOREIGN KEY (attribute_id) REFERENCES attribute(id) ON DELETE CASCADE;

-- Default partition to catch any records outside explicit range partitions
CREATE TABLE IF NOT EXISTS weather_attribute_default
    PARTITION OF weather_attribute DEFAULT;

-- Helper function to dynamically ensure a daily partition exists in current schema
CREATE OR REPLACE FUNCTION create_weather_partition(target_date timestamptz)
RETURNS text AS $$
DECLARE
    part_date date;
    part_name text;
    start_ts text;
    end_ts text;
BEGIN
    part_date := (target_date AT TIME ZONE 'UTC')::date;
    part_name := 'weather_attribute_y' || to_char(part_date, 'YYYY_MM_DD');
    start_ts := to_char(part_date, 'YYYY-MM-DD 00:00:00+00');
    end_ts := to_char(part_date + 1, 'YYYY-MM-DD 00:00:00+00');

    IF NOT EXISTS (
        SELECT 1 FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = current_schema()
          AND c.relname = part_name
    ) THEN
        EXECUTE format(
            'CREATE TABLE IF NOT EXISTS %I PARTITION OF weather_attribute FOR VALUES FROM (%L) TO (%L);',
            part_name, start_ts, end_ts
        );
        RETURN part_name;
    END IF;
    RETURN 'EXISTS';
END;
$$ LANGUAGE plpgsql;

-- Dynamically create daily partitions for the operational window (yesterday, today, tomorrow)
SELECT create_weather_partition((CURRENT_DATE - 1)::timestamptz);
SELECT create_weather_partition(CURRENT_DATE::timestamptz);
SELECT create_weather_partition((CURRENT_DATE + 1)::timestamptz);
