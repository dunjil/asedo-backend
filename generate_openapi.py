#!/usr/bin/env python3
"""
Generate static OpenAPI schema file
Run this script whenever you update your API to regenerate the OpenAPI schema
"""
import sys
import os
import json

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

# Import the FastAPI app
from app.main import app
from fastapi.openapi.utils import get_openapi

def generate_openapi_schema():
    """Generate and save OpenAPI schema to static file"""

    # Generate OpenAPI schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Save to static file
    output_file = os.path.join(os.path.dirname(__file__), 'static', 'openapi.json')

    # Create static directory if it doesn't exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w') as f:
        json.dump(openapi_schema, f, indent=2)

    print(f'✅ OpenAPI schema generated successfully')
    print(f'📁 Saved to: {output_file}')
    print(f'📊 Size: {len(json.dumps(openapi_schema))} bytes')

    return output_file

if __name__ == '__main__':
    generate_openapi_schema()
