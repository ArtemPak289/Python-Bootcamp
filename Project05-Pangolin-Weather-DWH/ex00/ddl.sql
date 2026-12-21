-- =============================================================================
-- Exercise 00: Initial Master Data Model (НСИ)
-- 3NF relational model for Russian cities, coordinates, descriptions,
-- coats of arms (binary BYTEA), attractions, and population.
-- =============================================================================

DROP TABLE IF EXISTS attraction CASCADE;
DROP TABLE IF EXISTS city CASCADE;

-- Master table for cities (3NF)
CREATE TABLE city (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    latitude NUMERIC(9, 6) NOT NULL,
    longitude NUMERIC(9, 6) NOT NULL,
    description TEXT NOT NULL,
    coat_of_arms BYTEA,
    population INTEGER NOT NULL
);

-- Related table for attractions (3NF: 1-to-many relationship)
CREATE TABLE attraction (
    id SERIAL PRIMARY KEY,
    city_id INTEGER NOT NULL REFERENCES city(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL
);

