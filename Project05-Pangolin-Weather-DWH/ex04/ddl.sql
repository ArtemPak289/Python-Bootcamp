-- =============================================================================
-- Exercise 04: Query Optimization
-- B-Tree indexes on operational (weather_attribute) and historical
-- (weather_attribute_history) partitioned tables to accelerate queries.
-- Note: city(name) and attribute(name) already have UNIQUE constraints,
-- which automatically maintain B-Tree unique indexes.
-- =============================================================================

-- 1. Operational data indexes (weather_attribute)
CREATE INDEX IF NOT EXISTS idx_weather_tsdate
    ON weather_attribute(ts_date);

CREATE INDEX IF NOT EXISTS idx_weather_city_attribute
    ON weather_attribute(city_id, attribute_id);

CREATE INDEX IF NOT EXISTS idx_weather_city_attr_date
    ON weather_attribute(city_id, attribute_id, ts_date DESC);


-- 2. Historical data indexes (weather_attribute_history)
CREATE INDEX IF NOT EXISTS idx_weather_history_tsdate
    ON weather_attribute_history(ts_date);

CREATE INDEX IF NOT EXISTS idx_weather_history_city_attribute
    ON weather_attribute_history(city_id, attribute_id);

CREATE INDEX IF NOT EXISTS idx_weather_history_city_attr_date
    ON weather_attribute_history(city_id, attribute_id, ts_date DESC);


-- 3. Supplemental foreign-key index for lookup joins
CREATE INDEX IF NOT EXISTS idx_attraction_city_id
    ON attraction(city_id);
