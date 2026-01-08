# Services and Careers Table Issues - Root Cause and Fixes

## Problem Summary
Services and careers tables were not working properly on the deployed server due to missing model registrations in SQLModel's metadata system.

## Root Cause Analysis

### What We Found:
1. **Missing Model Imports in `app/models/__init__.py`**
   - Only imported: `Admin`, `ContentSettings`, `BlogPost`, `Project`
   - Missing: `Career`, `Service`, `TeamMember`

2. **Missing Model Imports in `init_db.py`**
   - Only imported Admin and ContentSettings
   - When `create_db_and_tables()` was called, it didn't know about new models

3. **Missing Model Imports in `app/main.py`**
   - No explicit import of models module at startup
   - SQLModel metadata wasn't fully populated when app started

### Why This Caused Issues:
- SQLModel needs all models imported BEFORE calling `SQLModel.metadata.create_all()`
- When models aren't imported, they're not registered in SQLModel's metadata
- This causes "No unique identifier for this row" errors in pgAdmin
- API queries fail because SQLModel can't map database tables to Python models
- Tables created via raw SQL migrations have different constraints than those created via SQLModel

## Files Fixed

### 1. `/app/models/__init__.py` ✅
**Before:**
```python
from app.models.admin import Admin
from app.models.content import ContentSettings
from app.models.blog import BlogPost
from app.models.project import Project

__all__ = ["Admin", "ContentSettings", "BlogPost", "Project"]
```

**After:**
```python
from app.models.admin import Admin
from app.models.content import ContentSettings
from app.models.blog import BlogPost
from app.models.project import Project
from app.models.career import Career
from app.models.service import Service
from app.models.team import TeamMember

__all__ = ["Admin", "ContentSettings", "BlogPost", "Project", "Career", "Service", "TeamMember"]
```

### 2. `/deploy/app/models/__init__.py` ✅
Same changes as above for deployment version.

### 3. `/init_db.py` ✅
**Before:**
```python
from app.models.admin import Admin
from app.models.content import ContentSettings
```

**After:**
```python
# Import all models to ensure they're registered with SQLModel
from app.models import Admin, ContentSettings, BlogPost, Project, Career, Service, TeamMember
```

### 4. `/app/main.py` ✅
**Added:**
```python
# Import all models to ensure they're registered with SQLModel
from app import models  # This imports from app/models/__init__.py which has all models
```

### 5. `/deploy/app/main.py` ✅
Same changes as above for deployment version.

### 6. `/app/routes/services.py` & `/deploy/app/routes/services.py` ✅
**Updated delete endpoint to remove image files:**
- Now deletes associated image file when service is deleted
- Handles different image path formats
- Gracefully handles missing files

## Deployment Steps

### Step 1: Upload Updated Files to Production Server
Upload these files to your production server:
```
- deploy/app/models/__init__.py
- deploy/app/main.py
- deploy/app/routes/services.py
```

### Step 2: Fix pgAdmin "No Unique Identifier" Issue

**Option A: Refresh pgAdmin (Try this first)**
1. Right-click on services table → Refresh
2. Right-click on database → Refresh
3. Disconnect and reconnect server

**Option B: Recreate Table (if Option A doesn't work)**
Run this script on production:
```bash
cd ~/backend.asedoenergygroup.com
python3 migrations/fix_services_and_publish.py
```

This will:
- Backup existing data
- Drop and recreate table with proper structure
- Restore data with published=true
- Grant permissions
- Create indexes

### Step 3: Restart Backend Application
Restart your backend application on the server to load the new model imports.

For cPanel:
- Go to "Setup Python App"
- Click "Restart" button

### Step 4: Verify Everything Works
1. Check API endpoints:
   - GET /api/services/ (should return services)
   - POST /api/services/ (should create service)

2. Check pgAdmin:
   - Try editing a service row
   - Should work without "No unique identifier" error

## Prevention for Future Tables

When adding new tables in the future:

1. **Create the model** in `app/models/your_model.py`

2. **Import it** in `app/models/__init__.py`:
   ```python
   from app.models.your_model import YourModel
   __all__ = [..., "YourModel"]
   ```

3. **Run init_db.py** or let SQLModel create it at startup:
   ```bash
   python3 init_db.py
   ```

4. **Don't use raw SQL migrations** for creating tables - let SQLModel handle it through `create_db_and_tables()`

5. **If you must use SQL migrations**, make sure:
   - Model is imported in `__init__.py` first
   - Backend is restarted after adding imports

## Testing Checklist

- [ ] Services API GET endpoint works
- [ ] Services API POST endpoint works
- [ ] Services API DELETE endpoint works and removes image
- [ ] Careers API endpoints work
- [ ] pgAdmin can edit services table rows
- [ ] pgAdmin can edit careers table rows
- [ ] Backend starts without errors
- [ ] All services show as published=true

## Additional Notes

- The "No unique identifier" error in pgAdmin was due to CHECK constraints instead of proper NOT NULL constraints
- This happened because tables were created via raw SQL instead of SQLModel
- The fix recreates tables properly through SQLModel's metadata system
- All data is preserved during the fix process
