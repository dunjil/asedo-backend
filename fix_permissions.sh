#!/bin/bash

# Fix PostgreSQL permissions for asedrupq_backend user
# This script should be run on the CPanel server

cd /home/asedrupq/asedo-backend

echo "Fixing PostgreSQL permissions for services and careers tables..."

# Run the permission grants
psql -d asedrupq_backend1 << EOF
GRANT ALL PRIVILEGES ON TABLE services TO asedrupq_backend;
GRANT USAGE, SELECT ON SEQUENCE services_id_seq TO asedrupq_backend;
GRANT ALL PRIVILEGES ON TABLE careers TO asedrupq_backend;
GRANT USAGE, SELECT ON SEQUENCE careers_id_seq TO asedrupq_backend;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO asedrupq_backend;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO asedrupq_backend;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO asedrupq_backend;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO asedrupq_backend;
EOF

echo "Permissions fixed!"
echo ""
echo "Verifying permissions..."

# Verify the permissions
psql -d asedrupq_backend1 -c "SELECT table_name, grantee, privilege_type FROM information_schema.table_privileges WHERE grantee = 'asedrupq_backend' AND table_schema = 'public' AND table_name IN ('services', 'careers') ORDER BY table_name, privilege_type;"

echo ""
echo "Done!"
