#!/bin/bash
# Fix file structure and permissions for Passenger deployment

cd /home/asedrupq/backend.asedoenergygroup.com

echo "=== Fixing File Permissions ==="

# Make passenger_wsgi.py readable by Apache/Passenger
chmod 644 passenger_wsgi.py
echo "✓ Fixed passenger_wsgi.py permissions (644)"

# Make .htaccess readable
chmod 644 .htaccess
echo "✓ Fixed .htaccess permissions (644)"

# Make Python files readable
chmod 644 requirements.txt
chmod 644 init_db.py
chmod 644 run_migration_cpanel.py
chmod 644 .env
echo "✓ Fixed Python files permissions (644)"

# Make app directory and contents accessible
chmod 755 app
find app -type f -name "*.py" -exec chmod 644 {} \;
find app -type d -exec chmod 755 {} \;
echo "✓ Fixed app/ directory permissions"

# Ensure tmp directory exists with correct permissions
mkdir -p tmp
chmod 755 tmp
touch tmp/restart.txt
chmod 644 tmp/restart.txt
echo "✓ Created/fixed tmp/ directory"

# Create public directory if needed (some Passenger setups expect it)
mkdir -p public
chmod 755 public
echo "✓ Created public/ directory"

# Ensure uploads directory is accessible
if [ -d "uploads" ]; then
    chmod 755 uploads
    find uploads -type d -exec chmod 755 {} \;
    find uploads -type f -exec chmod 644 {} \;
    echo "✓ Fixed uploads/ directory permissions"
fi

echo ""
echo "=== File Structure Check ==="
echo "Required files and directories:"
ls -lh passenger_wsgi.py .htaccess requirements.txt tmp/restart.txt 2>/dev/null || echo "Some files missing!"

echo ""
echo "=== Current Directory Structure ==="
tree -L 2 -a . 2>/dev/null || find . -maxdepth 2 -type f -o -type d | head -20

echo ""
echo "=== Next Steps ==="
echo "1. Restart the Python app in cPanel → Setup Python App"
echo "2. Or touch tmp/restart.txt to trigger restart"
echo "3. Check logs: tail -f ~/logs/backend.asedoenergygroup.com_error.log"
echo ""
echo "Done! Now restart your Python app in cPanel."
