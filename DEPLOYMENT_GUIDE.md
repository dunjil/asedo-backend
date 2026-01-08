# ASEDO Backend Deployment Guide for cPanel

This guide will walk you through deploying your FastAPI backend to cPanel hosting.

## Prerequisites

- cPanel account with SSH access
- Python 3.9+ available on cPanel
- PostgreSQL database already set up (credentials in .env)
- Domain or subdomain configured to point to your backend

---

## Step 1: Prepare Your Local Files

### 1.1 Create a deployment package

```bash
cd /home/duna/Desktop/asedo-website/backend
```

### 1.2 Test locally one more time

```bash
# Activate virtual environment
source venv/bin/activate

# Run the server
uvicorn app.main:app --reload

# Test at http://localhost:8000/docs
```

---

## Step 2: Connect to cPanel via SSH

```bash
ssh yourusername@yourdomain.com
# or
ssh yourusername@server-ip-address
```

---

## Step 3: Set Up Directory Structure on cPanel

### 3.1 Create the backend directory

```bash
cd ~
mkdir -p asedo-backend
cd asedo-backend
```

### 3.2 Create uploads directory

```bash
mkdir -p uploads
chmod 755 uploads
```

---

## Step 4: Upload Files to cPanel

You have several options:

### Option A: Using SCP (from your local machine)

```bash
# From your local machine, not SSH
cd /home/duna/Desktop/asedo-website
scp -r backend/* yourusername@yourdomain.com:~/asedo-backend/
```

### Option B: Using cPanel File Manager

1. Log into cPanel
2. Open **File Manager**
3. Navigate to your home directory
4. Upload the entire `backend` folder
5. Extract if uploaded as ZIP

### Option C: Using Git (Recommended)

```bash
# On cPanel SSH
cd ~/asedo-backend
git clone https://github.com/yourusername/asedo-backend.git .
```

---

## Step 5: Set Up Python Virtual Environment on cPanel

### 5.1 Using cPanel's Python App Setup

1. Log into cPanel
2. Go to **"Setup Python App"** or **"Python Selector"**
3. Click **"Create Application"**
4. Configure:
   - **Python Version**: 3.9 or higher
   - **Application Root**: `asedo-backend`
   - **Application URL**: Your domain/subdomain (e.g., `api.yourdomain.com`)
   - **Application Startup File**: `passenger_wsgi.py`
   - **Application Entry Point**: `application`

5. Click **"Create"**

### 5.2 Manual Virtual Environment Setup (if Python App not available)

```bash
# SSH into cPanel
cd ~/asedo-backend

# Create virtual environment
python3.9 -m venv venv

# Activate it
source venv/bin/activate

# You should see (venv) in your prompt
```

---

## Step 6: Install Dependencies

```bash
# Make sure virtual environment is activated
source ~/virtualenv/asedo-backend/3.9/bin/activate

# Or if you created manually:
# source ~/asedo-backend/venv/bin/activate

# Install requirements
pip install --upgrade pip
pip install -r requirements.txt
```

**Common issues:**
- If `psycopg2-binary` fails, try: `pip install psycopg2-binary==2.9.9`
- If `cryptography` fails, you may need to contact cPanel support to install system dependencies

---

## Step 7: Configure Environment Variables

### 7.1 Copy and edit the production .env file

```bash
cd ~/asedo-backend
cp .env.production .env
nano .env
```

### 7.2 Update the following values:

```env
# Update database URL if different
DATABASE_URL=postgresql://asedrupq_backend:Asedo%40energygroup1024@localhost/asedrupq_backend1

# CRITICAL: Generate a strong secret key
SECRET_KEY=REPLACE_WITH_STRONG_RANDOM_STRING

# Update with your actual domain
FRONTEND_URL=https://yourdomain.com

# Set absolute path for uploads
UPLOAD_DIR=/home/yourusername/asedo-backend/uploads
```

### 7.3 Generate a secure SECRET_KEY

```bash
# Generate a random secret key
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the output and paste it as your `SECRET_KEY` in `.env`

---

## Step 8: Update .htaccess File

```bash
nano .htaccess
```

Update the paths with your actual cPanel username:

```apache
PassengerEnabled On
PassengerAppRoot /home/YOURUSERNAME/asedo-backend
PassengerAppType wsgi
PassengerStartupFile passenger_wsgi.py
PassengerPython /home/YOURUSERNAME/virtualenv/asedo-backend/3.9/bin/python3.9

SetEnv PYTHONPATH /home/YOURUSERNAME/asedo-backend

<FilesMatch "\.env$">
    Order allow,deny
    Deny from all
</FilesMatch>

<FilesMatch "\.py$">
    Order allow,deny
    Deny from all
</FilesMatch>

<FilesMatch "passenger_wsgi\.py$">
    Allow from all
</FilesMatch>
```

**Replace `YOURUSERNAME` with your actual cPanel username**

---

## Step 9: Initialize Database

```bash
cd ~/asedo-backend
source ~/virtualenv/asedo-backend/3.9/bin/activate

# Run database initialization
python init_db.py
```

This will create all the necessary tables in your PostgreSQL database.

---

## Step 10: Set Up Domain/Subdomain

### Option A: Main Domain
If deploying to main domain (e.g., `yourdomain.com`):
1. Point your `.htaccess` in `public_html` to the backend directory
2. Or move backend files to `public_html`

### Option B: Subdomain (Recommended)
Create a subdomain for API (e.g., `api.yourdomain.com`):

1. In cPanel, go to **"Subdomains"**
2. Create subdomain: `api` (becomes `api.yourdomain.com`)
3. Set Document Root to: `/home/yourusername/asedo-backend`
4. The `.htaccess` file in `asedo-backend` will handle the rest

---

## Step 11: Restart the Application

### Using cPanel Python App Manager
1. Go to **"Setup Python App"**
2. Find your application
3. Click **"Restart"**

### Manual Restart
```bash
# Create/touch a restart file
touch ~/asedo-backend/tmp/restart.txt
```

Or restart via cPanel:
```bash
# Kill passenger processes
pkill -f passenger
```

---

## Step 12: Test Your Deployment

### 12.1 Test the API

Visit in your browser:
- `https://api.yourdomain.com/` - Should show API info
- `https://api.yourdomain.com/health` - Should return `{"status": "healthy"}`
- `https://api.yourdomain.com/docs` - FastAPI interactive documentation

### 12.2 Test Database Connection

Check the logs:
```bash
cd ~/asedo-backend
cat logs/app.log  # if logging is set up
```

Or check Passenger logs:
```bash
tail -f ~/asedo-backend/tmp/passenger.log
```

### 12.3 Test Image Upload

1. Log into admin panel
2. Try uploading an image
3. Check if it appears in `/home/yourusername/asedo-backend/uploads/YYYY/MM/`

---

## Step 13: Update Frontend Configuration

Update your Next.js frontend to point to the production API:

```env
# frontend/.env.production
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

---

## Troubleshooting

### Issue: 500 Internal Server Error

**Check Passenger logs:**
```bash
tail -f ~/asedo-backend/tmp/passenger.log
```

**Common causes:**
- Wrong Python path in `.htaccess`
- Missing dependencies in `requirements.txt`
- Database connection errors
- Wrong file permissions

### Issue: Database Connection Failed

**Verify database credentials:**
```bash
psql -U asedrupq_backend -d asedrupq_backend1 -h localhost
# Enter password when prompted
```

**Check `.env` file:**
- Ensure `@` symbol is encoded as `%40` in DATABASE_URL
- Verify database name, username, and password

### Issue: Import Errors

```bash
# Activate virtual environment
source ~/virtualenv/asedo-backend/3.9/bin/activate

# Try importing manually
python -c "from app.main import app; print('Success!')"
```

### Issue: File Upload Not Working

**Check directory permissions:**
```bash
ls -la ~/asedo-backend/uploads
chmod 755 ~/asedo-backend/uploads
```

**Check .env UPLOAD_DIR:**
- Must be absolute path: `/home/yourusername/asedo-backend/uploads`
- Not relative path: `uploads`

### Issue: CORS Errors

**Update `.env`:**
```env
FRONTEND_URL=https://youractualfrontend.com
```

**Or in production, edit `app/main.py` to add specific origins:**
```python
allow_origins=[
    "https://yourdomain.com",
    "https://www.yourdomain.com"
]
```

---

## File Permissions Checklist

```bash
cd ~/asedo-backend

# Application files
chmod 755 .
chmod 644 *.py
chmod 644 requirements.txt
chmod 644 .htaccess
chmod 600 .env  # Protect sensitive file

# Uploads directory
chmod 755 uploads
chmod 755 uploads/*  # Year directories
chmod 755 uploads/*/*  # Month directories
chmod 644 uploads/*/*/*  # Uploaded files

# Logs directory (if exists)
mkdir -p logs
chmod 755 logs
```

---

## Security Checklist

- [ ] Changed `SECRET_KEY` to a strong random value
- [ ] `.env` file is not publicly accessible (protected by `.htaccess`)
- [ ] Removed `"*"` from CORS allowed origins in production
- [ ] Database password is strong and URL-encoded
- [ ] SSL certificate installed (HTTPS enabled)
- [ ] Admin password is strong
- [ ] File upload size limits are reasonable (currently 5MB)
- [ ] Regular backups configured for database and uploads

---

## Maintenance

### Updating the Application

```bash
# SSH into server
cd ~/asedo-backend

# Backup database first!
pg_dump -U asedrupq_backend asedrupq_backend1 > backup_$(date +%Y%m%d).sql

# Pull latest code
git pull origin main

# Activate virtual environment
source ~/virtualenv/asedo-backend/3.9/bin/activate

# Install any new dependencies
pip install -r requirements.txt

# Restart application
touch tmp/restart.txt
```

### Monitoring Logs

```bash
# Passenger logs
tail -f ~/asedo-backend/tmp/passenger.log

# Error logs (if configured)
tail -f ~/asedo-backend/logs/error.log
```

### Database Backups

```bash
# Manual backup
pg_dump -U asedrupq_backend asedrupq_backend1 > backup.sql

# Restore from backup
psql -U asedrupq_backend asedrupq_backend1 < backup.sql
```

---

## Performance Optimization

### 1. Enable Passenger Performance Features

In `.htaccess`, add:
```apache
PassengerMaxPoolSize 6
PassengerMinInstances 1
PassengerMaxRequests 1000
```

### 2. Database Connection Pooling

Already handled by SQLModel/SQLAlchemy

### 3. Static File Serving

Consider serving uploaded images via Apache directly (faster):
```apache
# In .htaccess
<Directory "/home/yourusername/asedo-backend/uploads">
    Options -Indexes +FollowSymLinks
    AllowOverride None
    Require all granted
</Directory>
```

---

## Support

If you encounter issues:
1. Check Passenger logs: `~/asedo-backend/tmp/passenger.log`
2. Check cPanel error logs in cPanel interface
3. Verify all paths in `.htaccess` are correct
4. Ensure virtual environment is activated when running commands
5. Contact cPanel support for server-specific issues

---

## Quick Reference Commands

```bash
# SSH into cPanel
ssh yourusername@yourdomain.com

# Activate virtual environment
source ~/virtualenv/asedo-backend/3.9/bin/activate

# Restart application
touch ~/asedo-backend/tmp/restart.txt

# View logs
tail -f ~/asedo-backend/tmp/passenger.log

# Test database connection
psql -U asedrupq_backend -d asedrupq_backend1 -h localhost

# Check Python path
which python
python --version

# List installed packages
pip list

# Check file permissions
ls -la ~/asedo-backend
```

---

## Complete Deployment Checklist

- [ ] Upload all backend files to `~/asedo-backend`
- [ ] Create and activate virtual environment
- [ ] Install dependencies from `requirements.txt`
- [ ] Copy `.env.production` to `.env` and update values
- [ ] Generate and set strong `SECRET_KEY`
- [ ] Update `.htaccess` with correct username and paths
- [ ] Create `uploads` directory with proper permissions (755)
- [ ] Set up subdomain or domain to point to backend
- [ ] Run `init_db.py` to create database tables
- [ ] Restart Passenger application
- [ ] Test API endpoints (`/`, `/health`, `/docs`)
- [ ] Test admin login
- [ ] Test image upload functionality
- [ ] Update frontend `.env.production` with API URL
- [ ] Verify CORS settings
- [ ] Set up SSL certificate (HTTPS)
- [ ] Configure regular database backups
- [ ] Document any custom configurations

---

Your backend should now be successfully deployed to cPanel!
