# cPanel Database Migration Guide

## Overview
This guide will help you run the database migration on your cPanel server to add the `images` column to the `projects` table.

## Prerequisites
- SSH access to your cPanel server OR
- Terminal access through cPanel's Terminal feature

## Migration Files Included
1. `migrate_add_images.py` - Main migration script
2. `run_migration_cpanel.py` - cPanel-specific runner
3. `.env.production` - Production environment configuration

---

## Option 1: Using cPanel Terminal (Recommended)

### Step 1: Upload Files
1. Upload the entire backend folder to cPanel
2. Ensure `.env.production` is in place with correct database credentials

### Step 2: Access Terminal
1. Log in to your cPanel
2. Navigate to: **Advanced** → **Terminal**

### Step 3: Navigate to Backend Directory
```bash
cd ~/backend.asedoenergygroup.com
```

### Step 4: Activate Virtual Environment (if using one)
```bash
source venv/bin/activate
```

### Step 5: Run the Migration
```bash
python3 run_migration_cpanel.py
```

### Expected Output:
```
======================================================================
CPANEL DATABASE MIGRATION
======================================================================

This will add the 'images' column to the projects table
Database: asedrupq_backend1
----------------------------------------------------------------------

============================================================
Database Migration: Add images column to projects
============================================================

Checking if 'images' column exists...

Adding 'images' column to projects table...
✓ Successfully added 'images' column to projects table

Verifying column addition...
✓ Verified: Column 'images' exists with type 'json'

============================================================
Migration completed successfully!
============================================================

======================================================================
SUCCESS: Migration completed on cPanel server!
======================================================================
```

---

## Option 2: Using SSH

### Step 1: Connect via SSH
```bash
ssh username@backend.asedoenergygroup.com
```

### Step 2: Navigate to Backend Directory
```bash
cd ~/backend.asedoenergygroup.com
```

### Step 3: Run Migration
```bash
python3 run_migration_cpanel.py
```

---

## Verification

After running the migration, verify it worked:

```bash
python3 -c "from app.database import engine; from sqlalchemy import text, inspect; inspector = inspect(engine); cols = inspector.get_columns('projects'); print('Projects table columns:'); [print(f'  - {c[\"name\"]}: {c[\"type\"]}') for c in cols]"
```

You should see `images: JSON` in the output.

---

## Troubleshooting

### Error: "ModuleNotFoundError"
**Solution**: Install requirements first
```bash
pip install -r requirements.txt
```

### Error: "Cannot connect to database"
**Solution**: Check your `.env.production` file:
1. Verify `DATABASE_URL` has the correct credentials
2. Ensure PostgreSQL is running on cPanel
3. Check database name: `asedrupq_backend1`

### Error: "Permission denied"
**Solution**: Check file permissions
```bash
chmod +x run_migration_cpanel.py
```

### Migration Already Run?
If you see: `✓ Column 'images' already exists in projects table`
- This is **GOOD** - it means the migration was already applied
- You can safely proceed with deployment

---

## After Migration

Once the migration is complete:

1. **Restart your application** (if it's running)
   ```bash
   # Using systemd (if configured)
   sudo systemctl restart asedo-backend

   # Or through cPanel's Node.js/Python app interface
   ```

2. **Deploy your updated backend code** with the new changes

3. **Test the API** to ensure the images field is working:
   ```bash
   curl https://backend.asedoenergygroup.com/api/projects
   ```

---

## Database Credentials Reference

Based on your `.env.production`:
- **Database**: `asedrupq_backend1`
- **User**: `asedrupq_backend`
- **Password**: `Asedo@energygroup1024`
- **Host**: `localhost`

---

## Questions?

If you encounter any issues:
1. Check the error message carefully
2. Verify database credentials
3. Ensure all dependencies are installed
4. Check cPanel error logs

---

**Next Steps**: After migration completes successfully, proceed with deploying your updated backend code.
