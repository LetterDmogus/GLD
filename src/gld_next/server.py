from __future__ import annotations
import uvicorn
import traceback
from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from starlette.exceptions import HTTPException as StarletteHTTPException
from .utils_server import set_project_dir, cleanup_temp_dirs
from .routes_dashboard import router as dashboard_router
from .routes_editor import router as editor_router

app = FastAPI()
app.include_router(dashboard_router)
app.include_router(editor_router)

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, StarletteHTTPException):
        return await http_exception_handler(request, exc)
    print(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": type(exc).__name__}
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.on_event("shutdown")
async def shutdown_event():
    cleanup_temp_dirs()

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(request, "dashboard.html", {})

@app.get("/editor", response_class=HTMLResponse)
async def editor_index(request: Request):
    return templates.TemplateResponse(request, "editor.html", {})

def start_server(project_dir: Path):
    set_project_dir(project_dir)
    print(f"GLD Next IDE starting at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
