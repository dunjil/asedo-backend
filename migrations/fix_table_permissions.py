from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"
)

def upgrade():
    """Fix permissions for services and careers tables"""
    engine = create_engine(DATABASE_URL)

    # Database users to grant permissions to
    DB_USERS = ["asedrupq_backend", "asedrupq_asedrupq"]

    print("Fixing table permissions...")
    print(f"Database: {engine.url.database}")
    print(f"Host: {engine.url.host}")
    print(f"Users: {', '.join(DB_USERS)}")
    print()

    with engine.connect() as conn:
        try:
            for DB_USER in DB_USERS:
                print(f"\n--- Granting permissions to {DB_USER} ---")

                # Grant privileges on services table
                print(f"Granting privileges on services table to {DB_USER}...")
                conn.execute(text(f"GRANT ALL PRIVILEGES ON TABLE services TO {DB_USER};"))
                conn.execute(text(f"GRANT USAGE, SELECT ON SEQUENCE services_id_seq TO {DB_USER};"))
                print("✅ Services table permissions granted")

                # Grant privileges on careers table
                print(f"Granting privileges on careers table to {DB_USER}...")
                conn.execute(text(f"GRANT ALL PRIVILEGES ON TABLE careers TO {DB_USER};"))
                conn.execute(text(f"GRANT USAGE, SELECT ON SEQUENCE careers_id_seq TO {DB_USER};"))
                print("✅ Careers table permissions granted")

                # Grant privileges on all tables in public schema
                print(f"Granting privileges on all tables in public schema to {DB_USER}...")
                conn.execute(text(f"GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {DB_USER};"))
                conn.execute(text(f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {DB_USER};"))
                print("✅ All tables and sequences permissions granted")

                # Set default privileges for future tables
                print(f"Setting default privileges for future tables for {DB_USER}...")
                conn.execute(text(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO {DB_USER};"))
                conn.execute(text(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO {DB_USER};"))
                print("✅ Default privileges set")

            conn.commit()
            print()
            print("=" * 80)
            print("✅ All permissions fixed successfully for both users!")
            print("=" * 80)

            # Verify permissions for both users
            print("\nVerifying permissions...")
            for DB_USER in DB_USERS:
                result = conn.execute(text(f"""
                    SELECT table_name, grantee, privilege_type
                    FROM information_schema.table_privileges
                    WHERE grantee = '{DB_USER}'
                    AND table_schema = 'public'
                    AND table_name IN ('services', 'careers')
                    ORDER BY table_name, privilege_type;
                """))

                permissions = result.fetchall()
                if permissions:
                    print(f"\nPermissions for {DB_USER}:")
                    for perm in permissions:
                        print(f"  {perm[0]}: {perm[2]}")
                else:
                    print(f"\n⚠️  Warning: Could not verify permissions for {DB_USER}")

        except Exception as e:
            print(f"❌ Error: {e}")
            conn.rollback()
            raise

if __name__ == "__main__":
    upgrade()
