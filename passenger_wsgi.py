"""
Passenger WSGI file - Run FastAPI via Gunicorn/Uvicorn workers
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('ENVIRONMENT', 'production')

# Use Gunicorn with Uvicorn workers for better ASGI support
from gunicorn.app.base import BaseApplication
from app.main import app as fastapi_app

class StandaloneApplication(BaseApplication):
    def __init__(self, app, options=None):
        self.options = options or {}
        self.application = app
        super().__init__()

    def load_config(self):
        for key, value in self.options.items():
            self.cfg.set(key.lower(), value)

    def load(self):
        return self.application

# For Passenger, we need a WSGI callable
# We'll use a simple wrapper
from gunicorn.workers.sync import SyncWorker
import io

def application(environ, start_response):
    """WSGI application wrapper for Passenger"""
    # Import here to avoid circular imports
    from a2wsgi import ASGIMiddleware
    
    # Create WSGI wrapper
    wsgi_app = ASGIMiddleware(fastapi_app)
    
    # Call the WSGI app
    return wsgi_app(environ, start_response)
