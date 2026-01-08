# Troubleshooting Passenger Deployment

## Problem
Accessing `backend.asedoenergygroup.com` shows file listing instead of running the Python app.

## Root Cause
Passenger is not starting properly. This could be due to:
1. Python app not created in cPanel
2. Passenger configuration errors
3. Missing dependencies
4. Application startup errors

## Step-by-Step Fix

### Step 1: Verify Python App is Created in cPanel

1. Log into cPanel
2. Go to **"Setup Python App"**
3. Check if an app exists for `backend.asedoenergygroup.com`

**If NO app exists:**
- Click "Create Application"
- Python Version: **3.10.x** (or whatever matches your virtualenv)
- Application Root: `/home/asedrupq/backend.asedoenergygroup.com`
- Application URL: Leave blank (root domain)
- Application Startup File: `passenger_wsgi.py`
- Application Entry Point: `application`
- Click **"Create"**

**If app EXISTS:**
- Note the virtual environment path shown
- Click **"Stop App"** then **"Start App"**

### Step 2: Test with Minimal Passenger File

To verify Passenger itself works:

1. **Backup current passenger_wsgi.py:**
   ```bash
   mv passenger_wsgi.py passenger_wsgi_fastapi.py
   ```

2. **Copy test file:**
   ```bash
   cp passenger_wsgi_test.py passenger_wsgi.py
   ```

3. **Restart the Python app in cPanel**

4. **Visit** `https://backend.asedoenergygroup.com`
   - If you see "SUCCESS! Passenger is Working!" → Passenger works, issue is with FastAPI
   - If you still see file listing → Passenger not starting (see Step 3)

### Step 3: Check Passenger Logs

In cPanel File Manager or SSH:

```bash
# Check passenger log
tail -50 /home/asedrupq/logs/backend.asedoenergygroup.com_passenger.log

# Check error log
tail -50 /home/asedrupq/logs/backend.asedoenergygroup.com_error.log
```

Common errors:
- **"No module named 'X'"** → Missing dependency, install it in virtualenv
- **"Permission denied"** → File permissions issue
- **"WSGI application object is not callable"** → Wrong application entry point

### Step 4: Verify Dependencies (if FastAPI doesn't work)

If minimal test works but FastAPI doesn't:

1. **Enter the virtual environment in cPanel Terminal:**
   ```bash
   source /home/asedrupq/virtualenv/backend.asedoenergygroup.com/3.10/bin/activate
   ```

2. **Install ALL dependencies:**
   ```bash
   cd /home/asedrupq/backend.asedoenergygroup.com
   pip install -r requirements.txt
   ```

3. **Specifically ensure a2wsgi is installed:**
   ```bash
   pip install a2wsgi gunicorn uvicorn
   ```

4. **Restore FastAPI passenger file:**
   ```bash
   mv passenger_wsgi_fastapi.py passenger_wsgi.py
   ```

5. **Restart app in cPanel**

### Step 5: Check File Permissions

```bash
# Make sure passenger_wsgi.py is readable
chmod 644 /home/asedrupq/backend.asedoenergygroup.com/passenger_wsgi.py

# Make sure app directory is accessible
chmod 755 /home/asedrupq/backend.asedoenergygroup.com
chmod 755 /home/asedrupq/backend.asedoenergygroup.com/app
```

### Step 6: Verify .htaccess Upload

Make sure the updated `.htaccess` is uploaded to:
```
/home/asedrupq/backend.asedoenergygroup.com/.htaccess
```

**Key directives needed:**
- `PassengerEnabled On`
- `PassengerBaseURI /`
- `DirectoryIndex disabled`

### Step 7: Force Restart

In cPanel → Setup Python App:
1. Click **"Stop App"**
2. Wait 5 seconds
3. Click **"Start App"**
4. Click **"Restart"** button
5. Clear browser cache and visit the site

## Quick Checklist

- [ ] Python app created in cPanel Setup Python App
- [ ] Virtual environment path matches in .htaccess
- [ ] passenger_wsgi.py exists and is readable (chmod 644)
- [ ] All dependencies installed in virtualenv
- [ ] .htaccess uploaded with correct configuration
- [ ] App restarted in cPanel
- [ ] Checked error logs for specific errors

## If Nothing Works

The **nuclear option**:

1. Delete the Python app in cPanel
2. Delete the virtual environment folder
3. Re-create everything from scratch:
   - Create new Python app
   - Install all requirements
   - Upload all files
   - Restart

## Test Results

After fixing, you should be able to:
- Visit `https://backend.asedoenergygroup.com/` → See FastAPI docs or API response
- Visit `https://backend.asedoenergygroup.com/api/projects` → Get JSON response
- Visit `https://backend.asedoenergygroup.com/uploads/xxx.jpg` → See uploaded images
