"""
Debug version of Passenger WSGI file
This will help identify startup errors
"""
import sys
import os
import traceback

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

# Set environment to production
os.environ.setdefault('ENVIRONMENT', 'production')

# Log file for debugging
debug_log = os.path.join(os.path.dirname(__file__), 'passenger_debug.log')

def log_debug(message):
    """Write debug message to log file"""
    with open(debug_log, 'a') as f:
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"[{timestamp}] {message}\n")

try:
    log_debug("=" * 60)
    log_debug("Starting Passenger WSGI application")
    log_debug(f"Python version: {sys.version}")
    log_debug(f"Working directory: {os.getcwd()}")
    log_debug(f"ENVIRONMENT: {os.environ.get('ENVIRONMENT')}")

    # Try to load config
    log_debug("Loading configuration...")
    from app.config import settings
    log_debug(f"Config loaded: environment={settings.environment}")
    log_debug(f"Database URL prefix: {settings.database_url[:30]}...")
    log_debug(f"Upload dir: {settings.upload_dir}")

    # Try to import FastAPI app
    log_debug("Importing FastAPI app...")
    from app.main import app
    log_debug(f"App imported: {app.title}")
    log_debug(f"Routes count: {len(app.routes)}")

    # Try to create WSGI wrapper
    log_debug("Creating WSGI middleware...")
    from a2wsgi import WSGIMiddleware
    application = WSGIMiddleware(app)
    log_debug("WSGI application created successfully!")
    log_debug("=" * 60)

except Exception as e:
    error_msg = f"FATAL ERROR: {str(e)}\n{traceback.format_exc()}"
    log_debug(error_msg)

    # Create a simple WSGI app that returns the error
    def application(environ, start_response):
        status = '500 Internal Server Error'
        response_headers = [('Content-Type', 'text/plain')]
        start_response(status, response_headers)
        return [error_msg.encode('utf-8')]
