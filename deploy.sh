#!/bin/bash

# ASEDO Backend Deployment Verification Script
# Run this script on your cPanel server after deployment

echo "======================================"
echo "ASEDO Backend Deployment Verification"
echo "======================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check status
check_status() {
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ PASS${NC}"
        return 0
    else
        echo -e "${RED}✗ FAIL${NC}"
        return 1
    fi
}

# Get current directory
BACKEND_DIR="$HOME/asedo-backend"

echo "Checking deployment setup..."
echo ""

# 1. Check if backend directory exists
echo -n "1. Backend directory exists... "
if [ -d "$BACKEND_DIR" ]; then
    check_status
else
    echo -e "${RED}✗ FAIL${NC}"
    echo "   Directory not found: $BACKEND_DIR"
    exit 1
fi

# 2. Check if virtual environment exists
echo -n "2. Virtual environment exists... "
if [ -d "$HOME/virtualenv/asedo-backend" ] || [ -d "$BACKEND_DIR/venv" ]; then
    check_status
else
    check_status
    echo -e "${YELLOW}   Warning: No virtual environment found${NC}"
fi

# 3. Check if .env file exists
echo -n "3. .env file exists... "
if [ -f "$BACKEND_DIR/.env" ]; then
    check_status
else
    check_status
    echo -e "${RED}   ERROR: .env file not found!${NC}"
    echo "   Run: cp .env.production .env"
fi

# 4. Check if uploads directory exists
echo -n "4. Uploads directory exists... "
if [ -d "$BACKEND_DIR/uploads" ]; then
    check_status
else
    echo -e "${YELLOW}✗ MISSING${NC}"
    echo "   Creating uploads directory..."
    mkdir -p "$BACKEND_DIR/uploads"
    chmod 755 "$BACKEND_DIR/uploads"
    echo -e "${GREEN}   Created with permissions 755${NC}"
fi

# 5. Check uploads directory permissions
echo -n "5. Uploads directory permissions... "
UPLOAD_PERMS=$(stat -c "%a" "$BACKEND_DIR/uploads" 2>/dev/null)
if [ "$UPLOAD_PERMS" = "755" ] || [ "$UPLOAD_PERMS" = "775" ]; then
    check_status
else
    echo -e "${YELLOW}✗ INCORRECT (currently: $UPLOAD_PERMS)${NC}"
    echo "   Run: chmod 755 $BACKEND_DIR/uploads"
fi

# 6. Check if passenger_wsgi.py exists
echo -n "6. passenger_wsgi.py exists... "
if [ -f "$BACKEND_DIR/passenger_wsgi.py" ]; then
    check_status
else
    check_status
    echo -e "${RED}   ERROR: passenger_wsgi.py not found!${NC}"
fi

# 7. Check if .htaccess exists
echo -n "7. .htaccess file exists... "
if [ -f "$BACKEND_DIR/.htaccess" ]; then
    check_status
else
    check_status
    echo -e "${RED}   ERROR: .htaccess not found!${NC}"
fi

# 8. Check if requirements.txt exists
echo -n "8. requirements.txt exists... "
if [ -f "$BACKEND_DIR/requirements.txt" ]; then
    check_status
else
    check_status
    echo -e "${RED}   ERROR: requirements.txt not found!${NC}"
fi

# 9. Check Python version
echo -n "9. Python version (3.9+)... "
PYTHON_VERSION=$(python3 --version 2>&1 | grep -oP '\d+\.\d+' | head -1)
if [ ! -z "$PYTHON_VERSION" ]; then
    MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 9 ]; then
        echo -e "${GREEN}✓ PASS (Python $PYTHON_VERSION)${NC}"
    else
        echo -e "${YELLOW}✗ WARNING (Python $PYTHON_VERSION - need 3.9+)${NC}"
    fi
else
    echo -e "${RED}✗ FAIL (Python not found)${NC}"
fi

# 10. Check if app directory exists
echo -n "10. App directory exists... "
if [ -d "$BACKEND_DIR/app" ]; then
    check_status
else
    check_status
    echo -e "${RED}   ERROR: app directory not found!${NC}"
fi

echo ""
echo "======================================"
echo "Environment Configuration Check"
echo "======================================"
echo ""

if [ -f "$BACKEND_DIR/.env" ]; then
    # Check SECRET_KEY
    echo -n "11. SECRET_KEY configured... "
    if grep -q "SECRET_KEY=CHANGE-THIS" "$BACKEND_DIR/.env" || grep -q "SECRET_KEY=your-secret-key" "$BACKEND_DIR/.env"; then
        echo -e "${RED}✗ FAIL (Using default/placeholder)${NC}"
        echo -e "${YELLOW}   ACTION REQUIRED: Generate secure SECRET_KEY${NC}"
        echo "   Run: python3 -c \"import secrets; print(secrets.token_urlsafe(32))\""
    else
        check_status
    fi

    # Check DATABASE_URL
    echo -n "12. DATABASE_URL configured... "
    if grep -q "DATABASE_URL=" "$BACKEND_DIR/.env"; then
        check_status
    else
        echo -e "${RED}✗ FAIL${NC}"
    fi

    # Check FRONTEND_URL
    echo -n "13. FRONTEND_URL configured... "
    if grep -q "FRONTEND_URL=http://localhost" "$BACKEND_DIR/.env"; then
        echo -e "${YELLOW}✗ WARNING (Still set to localhost)${NC}"
        echo "   Update to production URL"
    elif grep -q "FRONTEND_URL=" "$BACKEND_DIR/.env"; then
        check_status
    else
        echo -e "${RED}✗ FAIL${NC}"
    fi

    # Check UPLOAD_DIR
    echo -n "14. UPLOAD_DIR configured... "
    if grep -q "UPLOAD_DIR=" "$BACKEND_DIR/.env"; then
        UPLOAD_DIR_VALUE=$(grep "UPLOAD_DIR=" "$BACKEND_DIR/.env" | cut -d= -f2)
        if [[ "$UPLOAD_DIR_VALUE" == /* ]]; then
            echo -e "${GREEN}✓ PASS (Absolute path)${NC}"
        else
            echo -e "${YELLOW}✗ WARNING (Relative path: $UPLOAD_DIR_VALUE)${NC}"
            echo "   Consider using absolute path: /home/$(whoami)/asedo-backend/uploads"
        fi
    else
        echo -e "${RED}✗ FAIL${NC}"
    fi
fi

echo ""
echo "======================================"
echo "Dependencies Check"
echo "======================================"
echo ""

# Activate virtual environment if it exists
if [ -d "$HOME/virtualenv/asedo-backend/3.9" ]; then
    source "$HOME/virtualenv/asedo-backend/3.9/bin/activate"
elif [ -d "$BACKEND_DIR/venv" ]; then
    source "$BACKEND_DIR/venv/bin/activate"
fi

# Check if key packages are installed
echo "15. Checking Python packages..."
PACKAGES=("fastapi" "uvicorn" "sqlmodel" "psycopg2" "python-jose" "passlib")
ALL_INSTALLED=true

for package in "${PACKAGES[@]}"; do
    echo -n "    - $package... "
    if python3 -c "import $package" 2>/dev/null; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${RED}✗${NC}"
        ALL_INSTALLED=false
    fi
done

if [ "$ALL_INSTALLED" = false ]; then
    echo -e "${YELLOW}   Some packages missing. Run: pip install -r requirements.txt${NC}"
fi

echo ""
echo "======================================"
echo "Database Connection Test"
echo "======================================"
echo ""

echo "16. Testing database connection..."
if [ -f "$BACKEND_DIR/.env" ]; then
    DB_URL=$(grep "DATABASE_URL=" "$BACKEND_DIR/.env" | cut -d= -f2-)
    if [ ! -z "$DB_URL" ]; then
        # Extract database credentials
        DB_NAME=$(echo $DB_URL | grep -oP '/\K[^?]+$')
        if [ ! -z "$DB_NAME" ]; then
            echo -n "    Connecting to database '$DB_NAME'... "
            # Try to connect (will prompt for password if needed)
            if command -v psql &> /dev/null; then
                psql -c "SELECT 1;" "$DB_URL" &>/dev/null
                check_status
            else
                echo -e "${YELLOW}⊘ SKIP (psql not available)${NC}"
            fi
        else
            echo -e "${YELLOW}    Cannot parse DATABASE_URL${NC}"
        fi
    else
        echo -e "${YELLOW}    DATABASE_URL not set${NC}"
    fi
else
    echo -e "${RED}    .env file not found${NC}"
fi

echo ""
echo "======================================"
echo "File Permissions Summary"
echo "======================================"
echo ""

echo "Current file permissions:"
ls -lah "$BACKEND_DIR" | head -10

echo ""
echo "======================================"
echo "Next Steps"
echo "======================================"
echo ""

echo "1. Review any failed checks above"
echo "2. Update .env file with production values"
echo "3. Generate secure SECRET_KEY if needed:"
echo "   python3 -c \"import secrets; print(secrets.token_urlsafe(32))\""
echo ""
echo "4. Update .htaccess with your username (replace YOURUSERNAME)"
echo ""
echo "5. Install dependencies if needed:"
echo "   source ~/virtualenv/asedo-backend/3.9/bin/activate"
echo "   pip install -r requirements.txt"
echo ""
echo "6. Initialize database:"
echo "   cd $BACKEND_DIR"
echo "   python init_db.py"
echo ""
echo "7. Restart the application:"
echo "   mkdir -p tmp"
echo "   touch tmp/restart.txt"
echo ""
echo "8. Test your API:"
echo "   Visit: https://yourdomain.com/"
echo "   Visit: https://yourdomain.com/health"
echo "   Visit: https://yourdomain.com/docs"
echo ""
echo "======================================"
echo "Deployment verification complete!"
echo "======================================"
