
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS core;

CREATE USER etl_user WITH PASSWORD 'etl_pass_2026';
CREATE USER viewer_user WITH PASSWORD 'viewer_pass_2026';

GRANT USAGE ON SCHEMA staging TO etl_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA staging TO etl_user;

GRANT USAGE ON SCHEMA core TO etl_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA core TO etl_user;

GRANT USAGE ON SCHEMA core TO viewer_user;
GRANT SELECT ON ALL TABLES IN SCHEMA core TO viewer_user;

ALTER DEFAULT PRIVILEGES IN SCHEMA staging GRANT ALL ON TABLES TO etl_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA core GRANT ALL ON TABLES TO etl_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA core GRANT SELECT ON TABLES TO viewer_user;

-- Dar permisos sobre las secuencias actuales en ambos esquemas
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA staging TO etl_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA core TO etl_user;

-- Asegurar que las secuencias que crees en el futuro también hereden el permiso
ALTER DEFAULT PRIVILEGES IN SCHEMA staging GRANT USAGE, SELECT ON SEQUENCES TO etl_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA core GRANT USAGE, SELECT ON SEQUENCES TO etl_user;

CREATE TABLE IF NOT EXISTS staging.raw_weather(
    city_name TEXT,
    temp FLOAT,
    humidity INT,
    wind_speed FLOAT,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS core.dim_location(
    location_key INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    city_name VARCHAR(100) UNIQUE,
    country VARCHAR(100),
    latitude FLOAT,
    longitude FLOAT
);

CREATE TABLE IF NOT EXISTS core.fact_weather(
    fact_key INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    location_key INT REFERENCES core.dim_location(location_key),
    temp_celsius FLOAT,
    humidity_pct INT,
    wind_kph FLOAT,
    timestamp_tz TIMESTAMPTZ,
    load_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);