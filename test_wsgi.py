#!/usr/bin/env python3
"""
Test script to verify passenger_wsgi.py works correctly
Run this on the server to diagnose issues
"""
import sys
import os

print("=" * 60)
print("WSGI Application Diagnostic Test")
print("=" * 60)

# Test 1: Python version
print(f"\n1. Python version: {sys.version}")

# Test 2: Current directory
print(f"\n2. Current directory: {os.getcwd()}")

# Test 3: sys.path
print(f"\n3. Python path:")
for path in sys.path[:5]:
    print(f"   - {path}")

# Test 4: Try importing FastAPI
try:
    import fastapi
    print(f"\n4. FastAPI version: {fastapi.__version__} ✓")
except ImportError as e:
    print(f"\n4. FastAPI import FAILED: {e} ✗")
    sys.exit(1)

# Test 5: Try importing a2wsgi
try:
    import a2wsgi
    print(f"5. a2wsgi found ✓")
except ImportError as e:
    print(f"5. a2wsgi import FAILED: {e} ✗")
    sys.exit(1)

# Test 6: Try importing the app
try:
    sys.path.insert(0, os.path.dirname(__file__))
    from app.main import app
    print(f"6. App imported successfully ✓")
    print(f"   App type: {type(app)}")
except Exception as e:
    print(f"6. App import FAILED: {e} ✗")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 7: Try creating WSGI application
try:
    from a2wsgi import ASGIMiddleware
    application = ASGIMiddleware(app)
    print(f"7. WSGI application created ✓")
    print(f"   Application type: {type(application)}")
except Exception as e:
    print(f"7. WSGI creation FAILED: {e} ✗")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 8: Check if application is callable
if callable(application):
    print(f"8. Application is callable ✓")
else:
    print(f"8. Application is NOT callable ✗")
    sys.exit(1)

print("\n" + "=" * 60)
print("All tests passed! WSGI application should work.")
print("=" * 60)
