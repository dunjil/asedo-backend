from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"
)

def diagnose():
    """Diagnose the pgAdmin 'No unique identifier' issue"""
    engine = create_engine(DATABASE_URL)

    print("=" * 70)
    print("DIAGNOSING PGADMIN ISSUE")
    print("=" * 70)

    with engine.connect() as conn:
        # Check if the table has OIDs (old PostgreSQL feature)
        print("\n1. Checking table OID configuration...")
        result = conn.execute(text("""
            SELECT
                relname,
                relhasoids,
                relkind
            FROM pg_class
            WHERE relname = 'services';
        """))

        for row in result:
            print(f"   Table: {row[0]}")
            print(f"   Has OIDs: {row[1]}")
            print(f"   Kind: {row[2]} (r=table)")

        # Check primary key in detail
        print("\n2. Checking primary key configuration...")
        result = conn.execute(text("""
            SELECT
                a.attname,
                format_type(a.atttypid, a.atttypmod) AS data_type,
                a.attnotnull,
                a.attnum
            FROM pg_index i
            JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
            WHERE i.indrelid = 'services'::regclass
            AND i.indisprimary;
        """))

        rows = result.fetchall()
        if rows:
            for row in rows:
                print(f"   PK Column: {row[0]}")
                print(f"   Type: {row[1]}")
                print(f"   Not Null: {row[2]}")
                print(f"   Position: {row[3]}")
        else:
            print("   ❌ NO PRIMARY KEY FOUND!")

        # Check for any weird constraints
        print("\n3. Checking all constraints...")
        result = conn.execute(text("""
            SELECT
                conname,
                contype,
                pg_get_constraintdef(oid) as definition
            FROM pg_constraint
            WHERE conrelid = 'services'::regclass
            ORDER BY contype;
        """))

        for row in result:
            constraint_type = {
                'p': 'PRIMARY KEY',
                'f': 'FOREIGN KEY',
                'u': 'UNIQUE',
                'c': 'CHECK'
            }.get(row[1], row[1])

            print(f"   {row[0]}: {constraint_type}")
            if row[1] == 'c':  # Show CHECK constraint details
                print(f"      Definition: {row[2]}")

        # Check the exact primary key index
        print("\n4. Checking primary key index...")
        result = conn.execute(text("""
            SELECT
                indexname,
                indexdef
            FROM pg_indexes
            WHERE tablename = 'services'
            AND indexdef LIKE '%PRIMARY KEY%';
        """))

        rows = result.fetchall()
        if rows:
            for row in rows:
                print(f"   Index: {row[0]}")
                print(f"   Definition: {row[1]}")
        else:
            print("   Checking alternative way...")
            result = conn.execute(text("""
                SELECT
                    i.relname as index_name,
                    am.amname as index_type,
                    idx.indisprimary as is_primary
                FROM pg_index idx
                JOIN pg_class i ON i.oid = idx.indexrelid
                JOIN pg_am am ON i.relam = am.oid
                WHERE idx.indrelid = 'services'::regclass
                AND idx.indisprimary = true;
            """))

            for row in result:
                print(f"   Index: {row[0]}")
                print(f"   Type: {row[1]}")
                print(f"   Is Primary: {row[2]}")

        # Try a simple select to see what pgAdmin sees
        print("\n5. Testing data retrieval...")
        result = conn.execute(text("""
            SELECT id, title, slug
            FROM services
            ORDER BY id
            LIMIT 3;
        """))

        print("   Sample rows:")
        for row in result:
            print(f"     ID={row[0]}: {row[1]} ({row[2]})")

        print("\n" + "=" * 70)
        print("DIAGNOSIS COMPLETE")
        print("=" * 70)

if __name__ == "__main__":
    diagnose()
