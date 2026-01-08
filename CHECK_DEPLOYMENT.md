# Troubleshooting "It works!" Default Page

When you see "It works! Python 3.10.18" instead of your FastAPI application, it means Passenger is running but your application hasn't loaded properly.

## Step 1: Check Passenger Logs

SSH into your server and check the logs:

```bash
# Check the main error log
tail -50 /home/asedrupq/logs/asedo-backend_error_log

# Or check passenger log
tail -50 /home/asedrupq/logs/backend.asedoenergygroup.com_error_log
```

Look for errors related to:
- Import errors (missing modules)
- Database connection issues
- Configuration errors

## Step 2: Test passenger_wsgi.py Manually

Try running the application manually to see if there are any errors:

```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
cd /home/asedrupq/asedo-backend
python -c "from passenger_wsgi import application; print('Application loaded successfully:', application)"
```

This should import your application and show if there are any errors.

## Step 3: Check if All Dependencies Are Installed

Make sure `a2wsgi` is installed:

```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
pip list | grep a2wsgi
```

If not installed:
```bash
pip install a2wsgi==1.10.6
```

## Step 4: Verify .htaccess Configuration

Check that your `.htaccess` file is correct:

```bash
cat /home/asedrupq/asedo-backend/.htaccess
```

It should contain:
```apache
PassengerEnabled On
PassengerAppRoot /home/asedrupq/asedo-backend
```

## Step 5: Check File Permissions

Make sure passenger_wsgi.py is readable:

```bash
ls -la /home/asedrupq/asedo-backend/passenger_wsgi.py
chmod 644 /home/asedrupq/asedo-backend/passenger_wsgi.py
```

## Step 6: Force Restart Passenger

```bash
mkdir -p /home/asedrupq/asedo-backend/tmp
touch /home/asedrupq/asedo-backend/tmp/restart.txt
```

Wait 10-15 seconds, then check the URL again.

## Step 7: Check Python App Configuration in cPanel

Go to cPanel → Setup Python App → Click on your application

Verify:
- **Application root**: `/home/asedrupq/asedo-backend`
- **Application startup file**: `passenger_wsgi.py`
- **Application Entry point**: `application`

If any of these are wrong, update them and restart.

## Step 8: Common Issues and Solutions

### Issue: ModuleNotFoundError for 'a2wsgi'
**Solution**: Install it in the virtual environment:
```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
pip install a2wsgi==1.10.6
touch /home/asedrupq/asedo-backend/tmp/restart.txt
```

### Issue: Database connection error
**Solution**: Check your .env file has correct database credentials
```bash
cat /home/asedrupq/asedo-backend/.env | grep DATABASE_URL
```

### Issue: Import errors for app modules
**Solution**: Make sure you're in the correct directory and all files are uploaded:
```bash
ls -la /home/asedrupq/asedo-backend/app/
```

### Issue: Passenger shows "It works!" but application won't load
**Solution**: The issue is likely in passenger_wsgi.py. Check error logs:
```bash
tail -100 /home/asedrupq/logs/asedo-backend_error_log
```

## Step 9: Test Direct WSGI Import

Create a test file to verify the WSGI application loads:

```bash
cd /home/asedrupq/asedo-backend
cat > test_app.py << 'EOF'
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

try:
    from app.main import app
    print("✓ FastAPI app imported successfully")
    print(f"  App type: {type(app)}")

    from a2wsgi import ASGIMiddleware
    print("✓ a2wsgi imported successfully")

    application = ASGIMiddleware(app)
    print("✓ WSGI application created successfully")
    print(f"  Application type: {type(application)}")

except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
EOF

source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
python test_app.py
```

This will show exactly where the problem is.

## Step 10: Alternative - Check if FastAPI is Running

If all else fails, you can temporarily test with uvicorn to see if the app itself works:

```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
cd /home/asedrupq/asedo-backend
python -c "from app.main import app; import uvicorn; uvicorn.run(app, host='0.0.0.0', port=8000)"
```

Then visit: `http://backend.asedoenergygroup.com:8000/docs`

If this works, the issue is with Passenger configuration, not your app.

## What to Share for Help

If none of these work, share:
1. The last 50 lines of error log: `tail -50 /home/asedrupq/logs/asedo-backend_error_log`
2. Output of the test_app.py script
3. Your Python app configuration from cPanel (screenshot or settings)
