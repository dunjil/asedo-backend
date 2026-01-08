from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"
)

def fix_and_publish():
    """Fix services table structure and set all services to published=true"""
    engine = create_engine(DATABASE_URL)

    print("=" * 70)
    print("FIXING SERVICES TABLE AND PUBLISHING ALL SERVICES")
    print("=" * 70)

    with engine.connect() as conn:
        # Step 1: Backup existing data
        print("\n1. Backing up existing data...")
        try:
            result = conn.execute(text("SELECT * FROM services"))
            backup_data = result.fetchall()
            columns = result.keys()
            print(f"   ✅ Backed up {len(backup_data)} rows")
        except Exception as e:
            print(f"   ❌ Error backing up data: {e}")
            return

        # Step 2: Drop and recreate table with proper structure
        print("\n2. Recreating table with proper structure...")
        try:
            conn.execute(text("DROP TABLE IF EXISTS services CASCADE"))
            conn.commit()
            print("   ✅ Old table dropped")

            # Create new table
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
            print("   ✅ New table created with proper structure")

        except Exception as e:
            print(f"   ❌ Error creating table: {e}")
            return

        # Step 3: Create indexes
        print("\n3. Creating indexes...")
        try:
            conn.execute(text("CREATE INDEX idx_services_slug ON services(slug);"))
            conn.execute(text("CREATE INDEX idx_services_title ON services(title);"))
            conn.execute(text("CREATE INDEX idx_services_published ON services(published);"))
            conn.execute(text('CREATE INDEX idx_services_order ON services("order");'))
            conn.commit()
            print("   ✅ Indexes created")
        except Exception as e:
            print(f"   ⚠️  Warning: Error creating indexes: {e}")

        # Step 4: Restore data with published=true
        if backup_data:
            print(f"\n4. Restoring {len(backup_data)} rows (setting published=true)...")
            restored_count = 0

            for row in backup_data:
                try:
                    # Convert row to dict
                    row_dict = dict(zip(columns, row))

                    # Set published to true
                    row_dict['published'] = True

                    # Build insert statement
                    cols = ', '.join([f'"{col}"' for col in columns])
                    placeholders = ', '.join([f':{col}' for col in columns])
                    insert_sql = f"INSERT INTO services ({cols}) VALUES ({placeholders})"

                    conn.execute(text(insert_sql), row_dict)
                    restored_count += 1

                except Exception as e:
                    print(f"   ⚠️  Warning: Could not restore row {row_dict.get('id', 'unknown')}: {e}")

            conn.commit()
            print(f"   ✅ Restored {restored_count} rows (all set to published=true)")
        else:
            print("\n4. No data to restore")

        # Step 5: Grant permissions
        print("\n5. Granting permissions...")
        DB_USERS = ["asedrupq_backend", "asedrupq_asedrupq", "asedrupq"]

        for DB_USER in DB_USERS:
            try:
                conn.execute(text(f"GRANT ALL PRIVILEGES ON TABLE services TO {DB_USER};"))
                conn.execute(text(f"GRANT USAGE, SELECT ON SEQUENCE services_id_seq TO {DB_USER};"))
            except Exception as e:
                print(f"   ⚠️  Could not grant to {DB_USER}: {e}")

        conn.commit()
        print("   ✅ Permissions granted")

        # Step 6: Verify
        print("\n6. Verifying results...")

        # Check primary key
        result = conn.execute(text("""
            SELECT constraint_name, constraint_type
            FROM information_schema.table_constraints
            WHERE table_name = 'services'
            AND constraint_type = 'PRIMARY KEY';
        """))

        pk = result.fetchone()
        if pk:
            print(f"   ✅ Primary key: {pk[0]}")
        else:
            print("   ❌ No primary key found!")

        # Check data
        result = conn.execute(text("""
            SELECT id, title, published
            FROM services
            ORDER BY id;
        """))

        print("\n   Services in database:")
        for row in result:
            status = "✅ Published" if row[2] else "❌ Not Published"
            print(f"     ID {row[0]}: {row[1]} - {status}")

        # Count
        result = conn.execute(text("SELECT COUNT(*) FROM services"))
        count = result.scalar()

        result = conn.execute(text("SELECT COUNT(*) FROM services WHERE published = true"))
        published_count = result.scalar()

        print(f"\n   Total services: {count}")
        print(f"   Published: {published_count}")

        print("\n" + "=" * 70)
        print("✅ COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print("\nNext steps:")
        print("1. Refresh pgAdmin (Ctrl/Cmd + R or right-click > Refresh)")
        print("2. Disconnect and reconnect to database in pgAdmin")
        print("3. Try editing a service row")
        print("4. Restart your backend application")

if __name__ == "__main__":
    try:
        fix_and_publish()
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
        import traceback
        traceback.print_exc()
