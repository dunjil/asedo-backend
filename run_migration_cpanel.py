#!/usr/bin/env python3
"""
Migration script for cPanel deployment
This script will run the database migration on your cPanel server
"""
import os
import sys

# Ensure we're using the production environment
os.environ['ENVIRONMENT'] = 'production'

# Run the migration
print("=" * 70)
print("CPANEL DATABASE MIGRATION")
print("=" * 70)
print("\nThis will add the 'images' column to the projects table")
print("Database: asedrupq_backend1")
print("-" * 70)

try:
    from migrate_add_images import migrate as migrate_images
    from migrations import add_careers_table
    from migrations import add_services_table

    print("\n1. Running image column migration...")
    if migrate_images():
        print("✓ Image migration successful")
    else:
        print("✗ Image migration failed")
        sys.exit(1)

    print("\n2. Running careers table migration...")
    try:
        add_careers_table.upgrade()
        print("✓ Careers migration successful")
    except Exception as e:
        print(f"✗ Careers migration failed: {str(e)}")
        sys.exit(1)

    print("\n3. Running services table migration...")
    try:
        add_services_table.upgrade()
        print("✓ Services migration successful")
    except Exception as e:
        print(f"✗ Services migration failed: {str(e)}")
        sys.exit(1)

    print("\n" + "=" * 70)
    print("SUCCESS: All migrations completed on cPanel server!")
    print("=" * 70)
    sys.exit(0)

except Exception as e:
    print(f"\nFATAL ERROR: {str(e)}")
    print("\nPlease check:")
    print("  1. Database credentials are correct in .env.production")
    print("  2. PostgreSQL is accessible")
    print("  3. You have sufficient database permissions")
    sys.exit(1)
