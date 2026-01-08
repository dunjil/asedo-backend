# Fix for Slow /docs Loading on cPanel

## Problem
The `/docs` endpoint was loading very slowly (or indefinitely) on https://backend.asedoenergygroup.com/docs

## Root Causes
1. **ASGI to WSGI conversion overhead** - FastAPI is an ASGI framework, but Passenger on cPanel uses WSGI, requiring conversion via `a2wsgi`
2. **Security rules blocking routes** - `.htaccess` had `RedirectMatch 403 /app/` which blocked API routes
3. **Multiple HTTP requests** - Swagger UI makes many requests for assets, each going through the slow WSGI adapter
4. **No caching** - OpenAPI schema was regenerated on every request

## Solutions Implemented

### 1. Updated `.htaccess` (Lines 20-33)
- **Removed blanket `/app/` block** that was preventing API routes from working
- **Added granular security** that only blocks direct access to `.py` source files
- **Added Passenger performance optimizations**:
  - `PassengerMinInstances 2` - Keep 2 instances always running
  - `PassengerMaxPoolSize 6` - Allow up to 6 concurrent instances
  - `PassengerPoolIdleTime 0` - Never shut down idle processes
  - `PassengerMaxRequests 1000` - Recycle after 1000 requests
  - `PassengerPreStart` - Pre-warm the application

### 2. Updated `app/main.py`
- **Custom `/docs` endpoint** (Lines 66-105) - Inline HTML instead of FastAPI helper
  - Uses CDN for all Swagger UI assets
  - Reduces internal function calls
  - Faster HTML response

- **Added caching to `/openapi.json`** (Lines 88-98)
  - Cache-Control header: `public, max-age=3600` (1 hour)
  - Reduces regeneration of OpenAPI schema

- **Optimized imports** - Added `Response` and `HTMLResponse` for better control

### 3. Updated `passenger_wsgi.py`
- **Optimized a2wsgi configuration** (Line 32)
  - Set `executor=None` for better async handling

## Files Changed
1. `/backend/.htaccess` - Security and performance config
2. `/backend/app/main.py` - Custom docs endpoints with caching
3. `/backend/passenger_wsgi.py` - ASGI adapter optimization

## Deployment Steps

1. **Upload updated files to cPanel**:
   ```bash
   # Upload these files via cPanel File Manager or FTP:
   - backend/.htaccess
   - backend/app/main.py
   - backend/passenger_wsgi.py
   ```

2. **Restart the application**:
   - Go to cPanel → Setup Python App
   - Find your backend application
   - Click "Restart" button

3. **Clear browser cache**:
   - Hard refresh the browser (Ctrl+Shift+R or Cmd+Shift+R)
   - Or use incognito/private mode

4. **Test the endpoints**:
   - https://backend.asedoenergygroup.com/ - Should load instantly
   - https://backend.asedoenergygroup.com/health - Should return `{"status":"healthy"}`
   - https://backend.asedoenergygroup.com/docs - Should load Swagger UI quickly
   - https://backend.asedoenergygroup.com/openapi.json - Should return OpenAPI schema

## Expected Performance
- **Before**: 30+ seconds or infinite loading
- **After**: 2-5 seconds for initial load, <1 second for subsequent loads (due to caching)

## Additional Optimizations (If Still Slow)

If the `/docs` is still slow after these changes, consider:

1. **Use ReDoc instead** - Visit `/redoc` which is lighter than Swagger UI
2. **Increase Passenger resources** in cPanel Python App settings
3. **Check server logs** for errors:
   ```bash
   tail -f ~/logs/backend.asedoenergygroup.com-error.log
   ```

## Security Notes
The updated `.htaccess` maintains all security protections:
- ✅ Blocks `.env` files
- ✅ Blocks `.py` source files
- ✅ Blocks `.git` directory
- ✅ Blocks `venv` and `__pycache__`
- ✅ Allows API routes to function
- ✅ Allows static files (images, CSS, JS, fonts)
