"""
Migration script to add 'images' column to projects table
Run this script to update the database schema
"""
from sqlalchemy import text
from app.database import engine

def migrate():
    """Add images column to projects table"""
    print("=" * 60)
    print("Database Migration: Add images column to projects")
    print("=" * 60)

    with engine.connect() as connection:
        try:
            # Check if column already exists
            print("\nChecking if 'images' column exists...")
            result = connection.execute(text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name='projects'
                AND column_name='images';
            """))

            if result.fetchone():
                print("✓ Column 'images' already exists in projects table")
                return True

            # Add the images column
            print("\nAdding 'images' column to projects table...")
            connection.execute(text("""
                ALTER TABLE projects
                ADD COLUMN images JSON;
            """))

            connection.commit()
            print("✓ Successfully added 'images' column to projects table")

            # Verify the column was added
            print("\nVerifying column addition...")
            result = connection.execute(text("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name='projects'
                AND column_name='images';
            """))

            row = result.fetchone()
            if row:
                print(f"✓ Verified: Column 'images' exists with type '{row[1]}'")

            print("\n" + "=" * 60)
            print("Migration completed successfully!")
            print("=" * 60)
            return True

        except Exception as e:
            print(f"\n✗ Migration failed: {str(e)}")
            connection.rollback()
            return False


if __name__ == "__main__":
    migrate()
