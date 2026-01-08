from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"
)

def verify_and_fix():
    """Verify and fix the services table primary key for production"""
    engine = create_engine(DATABASE_URL)

    print(f"Connecting to database...")
    print(f"Database: {engine.url.database}")
    print(f"Host: {engine.url.host}")
    print()

    with engine.connect() as conn:
        print("=" * 60)
        print("CHECKING SERVICES TABLE PRIMARY KEY")
        print("=" * 60)

        # Check if table exists
        result = conn.execute(text("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_name = 'services'
            )
        """))

        if not result.fetchone()[0]:
            print("❌ Services table does not exist!")
            print("Run add_services_table.py first")
            return

        print("✅ Services table exists")

        # Check current primary key
        result = conn.execute(text("""
            SELECT constraint_name, column_name
            FROM information_schema.key_column_usage
            WHERE table_name = 'services'
            AND table_schema = 'public'
            AND constraint_name LIKE '%pkey%'
        """))

        pk_info = result.fetchall()

        if not pk_info:
            print("❌ NO PRIMARY KEY FOUND!")
            print("This is the problem! Adding primary key now...")

            try:
                # Add primary key constraint
                conn.execute(text("""
                    ALTER TABLE services
                    ADD CONSTRAINT services_pkey PRIMARY KEY (id);
                """))
                conn.commit()
                print("✅ Primary key constraint 'services_pkey' added successfully!")
            except Exception as e:
                print(f"Error adding primary key: {e}")
                print("\nTrying alternative approach...")
                try:
                    conn.rollback()
                    # Make sure id column is NOT NULL first
                    conn.execute(text("ALTER TABLE services ALTER COLUMN id SET NOT NULL;"))
                    conn.execute(text("ALTER TABLE services ADD CONSTRAINT services_pkey PRIMARY KEY (id);"))
                    conn.commit()
                    print("✅ Primary key added successfully!")
                except Exception as e2:
                    print(f"❌ Failed: {e2}")
                    return
        else:
            print(f"✅ Primary key exists: {pk_info[0][0]} on column '{pk_info[0][1]}'")

        # Check ID column configuration
        result = conn.execute(text("""
            SELECT
                column_name,
                column_default,
                is_nullable,
                data_type
            FROM information_schema.columns
            WHERE table_name = 'services'
            AND table_schema = 'public'
            AND column_name = 'id'
        """))

        col_info = result.fetchone()
        if col_info:
            print(f"\nID Column Configuration:")
            print(f"  - Name: {col_info[0]}")
            print(f"  - Type: {col_info[3]}")
            print(f"  - Nullable: {col_info[2]}")
            print(f"  - Default: {col_info[1]}")

            if col_info[1] and 'services_id_seq' in str(col_info[1]):
                print("  ✅ Sequence is properly configured")
            else:
                print("  ⚠️  Sequence might not be configured")

        # Check all constraints
        result = conn.execute(text("""
            SELECT
                tc.constraint_name,
                tc.constraint_type,
                string_agg(kcu.column_name, ', ') as columns
            FROM information_schema.table_constraints tc
            LEFT JOIN information_schema.key_column_usage kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            WHERE tc.table_name = 'services'
            AND tc.table_schema = 'public'
            GROUP BY tc.constraint_name, tc.constraint_type
            ORDER BY tc.constraint_type;
        """))

        print("\nAll Constraints:")
        for row in result:
            print(f"  - {row[0]}: {row[1]} on ({row[2]})")

        # Sample data
        result = conn.execute(text("SELECT id, title, slug FROM services LIMIT 3"))
        rows = result.fetchall()

        print(f"\nSample Data ({len(rows)} rows):")
        for row in rows:
            print(f"  - ID: {row[0]}, Title: {row[1]}, Slug: {row[2]}")

        print("\n" + "=" * 60)
        print("VERIFICATION COMPLETE")
        print("=" * 60)
        print("\nIf pgAdmin still shows 'No unique identifier':")
        print("1. Refresh pgAdmin (right-click table > Refresh)")
        print("2. Disconnect and reconnect to database in pgAdmin")
        print("3. Clear pgAdmin cache and restart pgAdmin")
        print("4. Try accessing the table through Query Tool instead")

if __name__ == "__main__":
    verify_and_fix()
