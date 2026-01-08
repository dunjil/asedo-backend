"""
Minimal WSGI test file to verify Passenger is working
Upload this temporarily as passenger_wsgi.py to test if Passenger is running
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def application(environ, start_response):
    """Minimal WSGI application for testing"""
    status = '200 OK'

    output = b'''
    <!DOCTYPE html>
    <html>
    <head><title>Passenger Test</title></head>
    <body>
        <h1 style="color: green;">SUCCESS! Passenger is Working!</h1>
        <p>Your Python application is running via Passenger.</p>
        <hr>
        <h2>Environment Info:</h2>
        <pre>Python Version: ''' + sys.version.encode('utf-8') + b'''
Python Path: ''' + sys.executable.encode('utf-8') + b'''
Working Directory: ''' + os.getcwd().encode('utf-8') + b'''
        </pre>
        <hr>
        <p>Next step: Replace passenger_wsgi.py with your actual FastAPI application.</p>
    </body>
    </html>
    '''

    response_headers = [
        ('Content-Type', 'text/html'),
        ('Content-Length', str(len(output)))
    ]

    start_response(status, response_headers)
    return [output]
