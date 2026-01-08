from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.openapi.docs import get_redoc_html
from fastapi.openapi.utils import get_openapi
from pathlib import Path
from typing import Dict, Any

from app.config import settings
from app.database import create_db_and_tables
from app.routes import auth, content, blog, projects, upload, team, careers, services, contact
# Import all models to ensure they're registered with SQLModel
from app import models  # This imports from app/models/__init__.py which has all models

# Create FastAPI app with custom docs URLs
app = FastAPI(
    title="ASEDO Energy Group API",
    description="Backend API for ASEDO Energy Group website",
    version="1.0.0",
    docs_url=None,   # Disable default docs (we use custom)
    redoc_url=None   # Disable default redoc (we use custom)
)

# OpenAPI schema cache (generated once at startup)
_openapi_schema_cache = None

def get_cached_openapi_schema() -> Dict[str, Any]:
    """
    Generate and cache OpenAPI schema
    Cached to avoid regeneration on every request
    """
    global _openapi_schema_cache
    if _openapi_schema_cache is None:
        _openapi_schema_cache = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )
    return _openapi_schema_cache


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploads
uploads_dir = Path(settings.upload_dir)
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

# Include API routers
app.include_router(auth.router)
app.include_router(content.router)
app.include_router(blog.router)
app.include_router(projects.router)
app.include_router(team.router)
app.include_router(upload.router)
app.include_router(careers.router, prefix="/api/careers", tags=["careers"])
app.include_router(services.router, prefix="/api/services", tags=["Services"])
app.include_router(contact.router, prefix="/api/contact", tags=["contact"])


@app.on_event("startup")
def on_startup():
    """Initialize database and pre-generate OpenAPI schema on startup"""
    create_db_and_tables()
    get_cached_openapi_schema()


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "ASEDO Energy Group API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy"}


@app.get("/openapi.json", include_in_schema=False)
def get_open_api_endpoint() -> Dict[str, Any]:
    """
    OpenAPI schema endpoint
    Returns cached schema for performance
    """
    return get_cached_openapi_schema()


@app.get("/docs", include_in_schema=False)
def custom_swagger_ui_html():
    """Swagger UI documentation interface"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ASEDO Energy Group API - Documentation</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.10.5/swagger-ui.css" />
        <link rel="icon" href="https://fastapi.tiangolo.com/img/favicon.png" />
        <style>
            body { margin: 0; padding: 0; }
            #loading { 
                position: fixed; 
                top: 50%; 
                left: 50%; 
                transform: translate(-50%, -50%);
                font-family: sans-serif;
                color: #666;
            }
        </style>
    </head>
    <body>
        <div id="loading">Loading API Documentation...</div>
        <div id="swagger-ui"></div>
        <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.10.5/swagger-ui-bundle.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.10.5/swagger-ui-standalone-preset.js"></script>
        <script>
            window.onload = function() {
                window.ui = SwaggerUIBundle({
                    url: '/openapi.json',
                    dom_id: '#swagger-ui',
                    presets: [
                        SwaggerUIBundle.presets.apis,
                        SwaggerUIStandalonePreset
                    ],
                    layout: "StandaloneLayout",
                    deepLinking: true,
                    persistAuthorization: true
                });
                document.getElementById('loading').style.display = 'none';
            };
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/redoc", include_in_schema=False)
def redoc_html():
    """ReDoc alternative documentation interface"""
    return get_redoc_html(
        openapi_url="/openapi.json",
        title=f"{app.title} - ReDoc",
    )
