-- Run this script as postgres user to set up the database
-- Command: sudo -u postgres psql -f setup_database.sql

-- Create user if not exists
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'asedrupq_backend') THEN
      CREATE USER asedrupq_backend WITH PASSWORD 'Asedo@energygroup1024';
   END IF;
END
$do$;

-- Create database if not exists
SELECT 'CREATE DATABASE asedrupq_backend1 OWNER asedrupq_backend'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'asedrupq_backend1')\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE asedrupq_backend1 TO asedrupq_backend;

\c asedrupq_backend1

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO asedrupq_backend;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO asedrupq_backend;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO asedrupq_backend;

-- Confirm setup
\du asedrupq_backend
\l asedrupq_backend1
