from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"
)

def fix_table_structure():
    """Fix the services table structure to work properly with pgAdmin"""
    engine = create_engine(DATABASE_URL)

    print("=" * 70)
    print("FIXING SERVICES TABLE STRUCTURE")
    print("=" * 70)

    with engine.connect() as conn:
        # First, backup the data
        print("\n1. Backing up existing data...")
        result = conn.execute(text("SELECT * FROM services"))
        backup_data = result.fetchall()
        columns = result.keys()
        print(f"   ✅ Backed up {len(backup_data)} rows")

        # Drop the old table
        print("\n2. Dropping old table...")
        conn.execute(text("DROP TABLE IF EXISTS services CASCADE"))
        conn.commit()
        print("   ✅ Table dropped")

        # Recreate the table with proper structure
        print("\n3. Creating new table with proper structure...")
        conn.execute(text("""
            CREATE TABLE services (
                id SERIAL PRIMARY KEY,
                slug VARCHAR(250) UNIQUE NOT NULL,
                title VARCHAR(300) NOT NULL,
                subtitle VARCHAR(500) NOT NULL,
                excerpt TEXT NOT NULL,
                image VARCHAR(500) NOT NULL,
                contact_email VARCHAR(200) NOT NULL,
                content JSONB NOT NULL,
                published BOOLEAN NOT NULL DEFAULT FALSE,
                "order" INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """))
        conn.commit()
        print("   ✅ Table created")

        # Create indexes
        print("\n4. Creating indexes...")
        conn.execute(text("CREATE INDEX idx_services_slug ON services(slug);"))
        conn.execute(text("CREATE INDEX idx_services_title ON services(title);"))
        conn.execute(text("CREATE INDEX idx_services_published ON services(published);"))
        conn.execute(text('CREATE INDEX idx_services_order ON services("order");'))
        conn.commit()
        print("   ✅ Indexes created")

        # Restore the data
        if backup_data:
            print(f"\n5. Restoring {len(backup_data)} rows...")
            for row in backup_data:
                # Build the insert statement
                placeholders = ', '.join([f':{col}' for col in columns])
                insert_sql = f"INSERT INTO services ({', '.join([f'\"{col}\"' for col in columns])}) VALUES ({placeholders})"

                # Convert row to dict
                row_dict = dict(zip(columns, row))

                conn.execute(text(insert_sql), row_dict)

            conn.commit()
            print("   ✅ Data restored")
        else:
            print("\n5. No data to restore")

        # Grant permissions
        print("\n6. Granting permissions...")
        DB_USERS = ["asedrupq_backend", "asedrupq_asedrupq", "asedrupq"]

        for DB_USER in DB_USERS:
            try:
                conn.execute(text(f"GRANT ALL PRIVILEGES ON TABLE services TO {DB_USER};"))
                conn.execute(text(f"GRANT USAGE, SELECT ON SEQUENCE services_id_seq TO {DB_USER};"))
            except Exception as e:
                print(f"   ⚠️  Warning: Could not grant permissions to {DB_USER}: {e}")

        conn.commit()
        print("   ✅ Permissions granted")

        # Verify the new structure
        print("\n7. Verifying new structure...")
        result = conn.execute(text("""
            SELECT constraint_name, constraint_type
            FROM information_schema.table_constraints
            WHERE table_name = 'services'
            AND constraint_type IN ('PRIMARY KEY', 'UNIQUE')
            ORDER BY constraint_type;
        """))

        print("   Constraints:")
        for row in result:
            print(f"     - {row[0]}: {row[1]}")

        # Check data
        result = conn.execute(text("SELECT COUNT(*) FROM services"))
        count = result.scalar()
        print(f"\n   ✅ Table has {count} rows")

        print("\n" + "=" * 70)
        print("✅ SERVICES TABLE STRUCTURE FIXED!")
        print("=" * 70)
        print("\nNext steps:")
        print("1. Refresh pgAdmin (right-click database > Refresh)")
        print("2. Try editing a row in the services table")
        print("3. If it still doesn't work, disconnect and reconnect pgAdmin")

if __name__ == "__main__":
    try:
        fix_table_structure()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
