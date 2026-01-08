"""
Migration: Add careers table
Created: 2026-01-05
"""

from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def upgrade():
    """Add careers table"""
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        # Create careers table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS careers (
                id SERIAL PRIMARY KEY,
                title VARCHAR NOT NULL,
                department VARCHAR NOT NULL,
                location VARCHAR NOT NULL,
                employment_type VARCHAR NOT NULL,
                published BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP
            );
        """))

        # Create index on published column for faster queries
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_careers_published
            ON careers(published);
        """))

        # Create index on created_at for ordering
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_careers_created_at
            ON careers(created_at DESC);
        """))

        conn.commit()
        print("✓ Careers table created successfully")
        print("✓ Indexes created successfully")

def downgrade():
    """Remove careers table"""
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        conn.execute(text("DROP TABLE IF EXISTS careers CASCADE;"))
        conn.commit()
        print("✓ Careers table dropped successfully")

if __name__ == "__main__":
    print("Running migration: Add careers table")
    upgrade()
    print("Migration completed successfully!")
