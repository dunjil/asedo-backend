-- Fix permissions for asedrupq_backend user on services and careers tables
-- Run this SQL in CPanel phpPgAdmin or PostgreSQL interface as the database owner

-- Connect to the correct database
\c asedrupq_backend1;

-- Grant all privileges on services table
GRANT ALL PRIVILEGES ON TABLE services TO asedrupq_backend;
GRANT USAGE, SELECT ON SEQUENCE services_id_seq TO asedrupq_backend;

-- Grant all privileges on careers table
GRANT ALL PRIVILEGES ON TABLE careers TO asedrupq_backend;
GRANT USAGE, SELECT ON SEQUENCE careers_id_seq TO asedrupq_backend;

-- Grant privileges on all other tables in public schema (if needed)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO asedrupq_backend;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO asedrupq_backend;

-- Set default privileges for future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO asedrupq_backend;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO asedrupq_backend;

-- Verify permissions
SELECT
    table_name,
    grantee,
    privilege_type
FROM information_schema.table_privileges
WHERE grantee = 'asedrupq_backend'
AND table_schema = 'public'
AND table_name IN ('services', 'careers')
ORDER BY table_name, privilege_type;
