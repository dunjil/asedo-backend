"""
Migration: Add description column to careers table
Created: 2026-03-20
"""

from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def upgrade():
    """Add description field to careers table"""
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        try:
            # Check if column exists first
            check_query = text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='careers' AND column_name='description';
            """)
            result = conn.execute(check_query).fetchone()

            if not result:
                # Add description column
                conn.execute(text("""
                    ALTER TABLE careers ADD COLUMN description TEXT;
                """))
                conn.commit()
                print("✓ 'description' column added to careers table successfully")
            else:
                print("ℹ 'description' column already exists in careers table")

        except Exception as e:
            print(f"✗ Error updating careers table: {e}")

def downgrade():
    """Remove description field from careers table"""
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        try:
            conn.execute(text("""
                ALTER TABLE careers DROP COLUMN IF EXISTS description;
            """))
            conn.commit()
            print("✓ 'description' column removed from careers table successfully")
        except Exception as e:
            print(f"✗ Error dropping column: {e}")

if __name__ == "__main__":
    print("Running migration: Add description to careers")
    upgrade()
    print("Migration completed!")
