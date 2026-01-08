from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"
)

def verify_and_fix():
    """Verify and fix the services table primary key"""
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        print("Checking services table primary key...")

        # Check current primary key
        result = conn.execute(text("""
            SELECT constraint_name, column_name
            FROM information_schema.key_column_usage
            WHERE table_name = 'services'
            AND constraint_name LIKE '%pkey%'
        """))

        pk_info = result.fetchall()
        if pk_info:
            print(f"✅ Primary key exists: {pk_info[0][0]} on column {pk_info[0][1]}")
        else:
            print("❌ No primary key found!")
            print("Adding primary key constraint...")
            conn.execute(text("""
                ALTER TABLE services
                ADD CONSTRAINT services_pkey PRIMARY KEY (id);
            """))
            conn.commit()
            print("✅ Primary key added")
            return

        # Check if ID column has proper sequence
        result = conn.execute(text("""
            SELECT column_default
            FROM information_schema.columns
            WHERE table_name = 'services' AND column_name = 'id'
        """))

        default = result.fetchone()[0]
        print(f"ID column default: {default}")

        if default and 'services_id_seq' in default:
            print("✅ ID sequence is properly configured")
        else:
            print("⚠️  ID sequence might not be properly configured")

        # Get sample data to verify
        result = conn.execute(text("SELECT id, title FROM services LIMIT 3"))
        print("\nSample data:")
        for row in result:
            print(f"  ID: {row[0]}, Title: {row[1]}")

        print("\n✅ Services table structure is valid")
        print("\nIf pgAdmin still shows 'No unique identifier', try:")
        print("1. Right-click the services table in pgAdmin")
        print("2. Select 'Refresh'")
        print("3. Or disconnect and reconnect to the database")

if __name__ == "__main__":
    verify_and_fix()
