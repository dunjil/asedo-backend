# ASEDO Energy Group Backend - cPanel Deployment Guide

## Quick Reference

**Application Type**: FastAPI (ASGI) with Passenger WSGI adapter
**Entry Point**: `passenger_wsgi.py` → `application`
**Application Root**: `/home/asedrupq/asedo-backend`
**Python Version**: 3.10 or higher
**Database**: PostgreSQL (`asedrupq_backend1`)
**Domain**: `backend.asedoenergygroup.com`

**Key Files**:
- `passenger_wsgi.py` - Passenger entry point (uses a2wsgi adapter)
- `.env` - Environment configuration (rename from `.env.production`)
- `.htaccess` - Passenger & security configuration
- `init_db.py` - Database initialization script

## Prerequisites
- cPanel account with Python app support
- SSH access to your cPanel account
- Domain configured: `backend.asedoenergygroup.com`
- PostgreSQL database already set up with credentials in `.env.production`

## Deployment Steps

### 1. Upload Files to cPanel

Upload all backend files to `/home/asedrupq/asedo-backend/` on your cPanel server:

```bash
# Use SFTP, cPanel File Manager, or rsync to upload:
# - All files from the backend directory
# - Ensure .env.production is uploaded
# - Ensure passenger_wsgi.py is in the root of asedo-backend
```

### 2. Remove Existing Virtual Environment (if needed)

If you get the error "Virtual environment already exists", run:

```bash
ssh asedrupq@yourdomain.com
rm -rf /home/asedrupq/virtualenv/asedo-backend
```

### 3. Set Up Python Application in cPanel

1. Log in to cPanel
2. Go to **"Setup Python App"** (under Software section)
3. Click **"Create Application"**
4. Configure the application:
   - **Python version**: 3.10 or higher
   - **Application root**: `/home/asedrupq/asedo-backend`
   - **Application URL**: `backend.asedoenergygroup.com` or `/` (depending on your setup)
   - **Application startup file**: `passenger_wsgi.py`
   - **Application Entry point**: `application`

5. Click **"Create"**

### 4. Install Dependencies

After creating the application:

1. In cPanel Python App interface, you'll see a command to enter the virtual environment
2. Click **"Enter to virtual environment"** or copy the command and run via SSH:

```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
cd /home/asedrupq/asedo-backend
```

3. Install requirements:

```bash
pip install -r requirements.txt
```

### 5. Set Up Environment Variables

Option A: Using cPanel interface
1. In the Python App settings, add environment variables:
   - Copy values from `.env.production`
   - Add each variable individually

Option B: Using .env file
1. Rename `.env.production` to `.env`:
```bash
cd /home/asedrupq/asedo-backend
mv .env.production .env
```

2. Ensure the file is not readable by others:
```bash
chmod 600 .env
```

### 6. Create Required Directories

```bash
# Create uploads directory for user-uploaded files
mkdir -p /home/asedrupq/asedo-backend/uploads
chmod 755 /home/asedrupq/asedo-backend/uploads

# Create tmp directory for Passenger restart functionality
mkdir -p /home/asedrupq/asedo-backend/tmp
chmod 755 /home/asedrupq/asedo-backend/tmp
```

### 7. Initialize Database

Run database initialization script:

```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
cd /home/asedrupq/asedo-backend
python init_db.py
```

This will:
- Create all database tables
- Optionally create an admin user (recommended for first deployment)
- Optionally create initial content settings

**Note**: You can also run just the table creation without prompts:
```bash
python -c "from app.database import create_db_and_tables; create_db_and_tables()"
```

### 8. Restart Application

In cPanel Python App interface:
1. Click **"Restart"** button
2. Or via SSH:
```bash
touch /home/asedrupq/asedo-backend/tmp/restart.txt
```

### 9. Verify Deployment

Test the API endpoints:

```bash
# Health check
curl https://backend.asedoenergygroup.com/

# API docs
curl https://backend.asedoenergygroup.com/docs
```

Or visit in browser:
- https://backend.asedoenergygroup.com/docs (API documentation)
- https://backend.asedoenergygroup.com/ (should return welcome message)

## Troubleshooting

### Virtual Environment Error
**Error**: "Virtual environment already exists"
**Solution**: Remove the existing virtual environment:
```bash
rm -rf /home/asedrupq/virtualenv/asedo-backend
```

### Application Not Found
**Error**: "No such application"
**Solution**: Ensure the Application root path is correct in cPanel Python App settings

### Database Connection Issues
**Error**: "could not connect to server"
**Solution**:
1. Verify database credentials in `.env`
2. Check PostgreSQL is running
3. Verify database exists: `psql -U asedrupq_backend -d asedrupq_backend1 -h localhost`

### Import Errors
**Error**: "ModuleNotFoundError"
**Solution**: Ensure all dependencies are installed in the virtual environment:
```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
pip install -r requirements.txt
```

### Permission Issues
**Error**: "Permission denied" for uploads
**Solution**:
```bash
chmod 755 /home/asedrupq/asedo-backend/uploads
chown asedrupq:asedrupq /home/asedrupq/asedo-backend/uploads
```

### CORS Issues
If frontend can't connect to backend:
1. Verify `FRONTEND_URL` in `.env` includes: `https://new.asedoenergygroup.com`
2. Check HTTPS is working on backend
3. Restart the application after changes

## File Structure on Server

```
/home/asedrupq/asedo-backend/
├── .env                      # Environment variables (renamed from .env.production)
├── .htaccess                # Passenger and security configuration
├── passenger_wsgi.py        # Application entry point
├── requirements.txt         # Python dependencies
├── init_db.py               # Database initialization script
├── app/
│   ├── main.py             # FastAPI application
│   ├── config.py           # Configuration settings
│   ├── database.py         # Database connection
│   ├── models/             # Database models
│   ├── routes/             # API routes
│   ├── schemas/            # Pydantic schemas
│   └── utils/              # Utility functions
├── uploads/                 # User uploaded files
└── tmp/
    └── restart.txt         # Touch this file to restart app
```

## Key Configuration Files

### passenger_wsgi.py
- Entry point for Passenger
- Uses `a2wsgi` to convert ASGI (FastAPI) to WSGI (Passenger)
- Located at: `/home/asedrupq/asedo-backend/passenger_wsgi.py`

### .htaccess
- Enables Passenger
- Sets application root
- Blocks access to `.env` and `.py` files
- Forces HTTPS

### .env
- Database credentials
- JWT secret key
- CORS origins
- Upload directory path

## Maintenance Commands

### Restart Application
```bash
touch /home/asedrupq/asedo-backend/tmp/restart.txt
```

### View Logs
Check cPanel error logs or application logs in:
```bash
/home/asedrupq/logs/
```

### Update Application
```bash
source /home/asedrupq/virtualenv/asedo-backend/3.10/bin/activate
cd /home/asedrupq/asedo-backend
git pull  # if using git
pip install -r requirements.txt
touch tmp/restart.txt
```

## Security Notes

1. ✅ `.env` file is blocked by `.htaccess`
2. ✅ `.py` files are blocked from direct access
3. ✅ HTTPS is enforced
4. ✅ JWT tokens are used for authentication
5. ✅ Database password uses URL encoding for special characters
6. ⚠️ Ensure SSH access is restricted
7. ⚠️ Keep dependencies updated regularly

## Production Checklist

- [ ] All files uploaded to `/home/asedrupq/asedo-backend/` including `init_db.py`
- [ ] `.env.production` renamed to `.env` with correct credentials
- [ ] Virtual environment removed if it existed previously
- [ ] Python app created in cPanel (Python 3.10+)
- [ ] Virtual environment activated
- [ ] Dependencies installed via `pip install -r requirements.txt`
- [ ] Database credentials verified in `.env`
- [ ] Database initialized using `python init_db.py`
- [ ] Admin user created during database initialization
- [ ] Upload directory created with correct permissions (`755`)
- [ ] Tmp directory created for Passenger restarts
- [ ] `.htaccess` file uploaded with Passenger configuration
- [ ] Application restarted via cPanel or `touch tmp/restart.txt`
- [ ] API root endpoint tested: `https://backend.asedoenergygroup.com/`
- [ ] API docs accessible: `https://backend.asedoenergygroup.com/docs`
- [ ] CORS configuration verified with frontend URL
- [ ] HTTPS working and enforced
- [ ] Frontend can successfully connect to backend API
- [ ] Admin login tested from frontend

## Support

If you encounter issues not covered here:
1. Check cPanel error logs
2. Review application logs
3. Test database connection separately
4. Verify all environment variables are set
5. Ensure Python version compatibility (3.10+)
