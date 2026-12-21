-- Enable pgvector and PostGIS extensions
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Create dedicated read-only role for Agent 2 (Healthcare Discovery Agent)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'swasthya_reader') THEN
        CREATE ROLE swasthya_reader WITH LOGIN PASSWORD 'swasthya_reader_ro_pass';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE swasthya_telangana TO swasthya_reader;
GRANT USAGE ON SCHEMA public TO swasthya_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO swasthya_reader;
