# DEPLOYMENT INSTRUCTIONS - Fix 500 Error & Slow /docs

## Current Status
- ❌ Getting 500 Internal Server Error
- ❌ /docs was loading very slowly

## Files to Upload (in order)

### 1. Upload `.htaccess` (MINIMAL VERSION)
**File:** `backend/.htaccess`

**Content:**
```apache
# Passenger Configuration
PassengerEnabled On
PassengerAppRoot /home/asedrupq/backend.asedoenergygroup.com
PassengerStartupFile passenger_wsgi.py
PassengerAppType wsgi
PassengerPython /home/asedrupq/virtualenv/backend.asedoenergygroup.com/3.10/bin/python
PassengerBaseURI /
```

**Why minimal:** This removes ALL security rules temporarily to ensure the app works first. We'll add security back after confirming it works.

### 2. Upload `passenger_wsgi.py` (CLEAN VERSION)
**File:** `backend/passenger_wsgi.py`

This is the simplified version without the try/except block.

### 3. Upload `app/main.py` (OPTIMIZED DOCS)
**File:** `backend/app/main.py`

This includes the custom /docs endpoint with CDN assets.

## Step-by-Step Deployment

1. **Backup current files on server** (via cPanel File Manager)
   - Right-click `.htaccess` → Download
   - Right-click `passenger_wsgi.py` → Download
   - Right-click `app/main.py` → Download

2. **Upload new files** (via cPanel File Manager or FTP)
   - Upload new `.htaccess` to `/home/asedrupq/backend.asedoenergygroup.com/`
   - Upload new `passenger_wsgi.py` to `/home/asedrupq/backend.asedoenergygroup.com/`
   - Upload new `app/main.py` to `/home/asedrupq/backend.asedoenergygroup.com/app/`

3. **Restart the Python application**
   - Go to cPanel → Setup Python App
   - Find "backend.asedoenergygroup.com"
   - Click "Restart" button
   - **IMPORTANT:** Wait 10-15 seconds for the restart to complete

4. **Test endpoints** (in this order)
   - ✅ https://backend.asedoenergygroup.com/health
     - Should return: `{"status":"healthy"}`
   - ✅ https://backend.asedoenergygroup.com/
     - Should return: `{"message":"ASEDO Energy Group API","version":"1.0.0","docs":"/docs"}`
   - ✅ https://backend.asedoenergygroup.com/openapi.json
     - Should return: JSON schema
   - ✅ https://backend.asedoenergygroup.com/docs
     - Should load Swagger UI (may take 5-10 seconds first time)

## If Still Getting 500 Error

### Check Server Logs
1. In cPanel, go to File Manager
2. Navigate to `/home/asedrupq/logs/`
3. Open `backend.asedoenergygroup.com-error.log`
4. Look for the most recent error (scroll to bottom)
5. Share the error message

### Common Issues

**Issue 1: Module not found (a2wsgi)**
```bash
# SSH into server and run:
source /home/asedrupq/virtualenv/backend.asedoenergygroup.com/3.10/bin/activate
pip install a2wsgi
```

**Issue 2: Wrong Python path**
- Verify in cPanel → Setup Python App that Python version is 3.10
- Verify the path matches: `/home/asedrupq/virtualenv/backend.asedoenergygroup.com/3.10/bin/python`

**Issue 3: Database connection error**
- Check that `.env` file exists on server
- Verify DATABASE_URL is correct

### Alternative: Test with Original Files
If the new files don't work, restore your backup files and the site should go back to working (even if /docs is slow).

## Once Working: Add Security Back

After confirming the app works with the minimal `.htaccess`, you can add security rules back:

```apache
# Passenger Configuration
PassengerEnabled On
PassengerAppRoot /home/asedrupq/backend.asedoenergygroup.com
PassengerStartupFile passenger_wsgi.py
PassengerAppType wsgi
PassengerPython /home/asedrupq/virtualenv/backend.asedoenergygroup.com/3.10/bin/python
PassengerBaseURI /

# Block access to sensitive files
<FilesMatch "\.(env|py|pyc|log)$">
    Order allow,deny
    Deny from all
</FilesMatch>

# Block access to hidden files
<FilesMatch "^\.">
    Order allow,deny
    Deny from all
</FilesMatch>
```

Add rules one at a time and test after each addition to find which rule causes issues.

## Expected Result
- ✅ Site loads without 500 error
- ✅ /docs loads in 5-10 seconds (first time)
- ✅ /docs loads in 1-2 seconds (subsequent visits, due to caching)
- ✅ All API endpoints work correctly
