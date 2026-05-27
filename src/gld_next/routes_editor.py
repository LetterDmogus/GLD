import os
import traceback
import yaml
from typing import Optional
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from pydantic import BaseModel
from jinja2 import Environment, FileSystemLoader
from .core import Project
from .renderer import PDFRenderer
from . import utils_server
from .routes_dashboard import get_projects_dir

router = APIRouter()

class FileContent(BaseModel):
    content: str

class BibEntry(BaseModel):
    id: str
    author: str
    year: str
    title: str
    text: str

class BuildRequest(BaseModel):
    output_path: Optional[str] = None

def get_template_env(theme_name: str = "default"):
    theme_path = Path("themes") / theme_name
    if not theme_path.exists():
        theme_path = Path("themes") / "default"
    return Environment(loader=FileSystemLoader(str(theme_path)))

@router.get("/api/files")
async def list_files():
    project = Project(utils_server.PROJECT_DIR)
    sections_dir = utils_server.PROJECT_DIR / "sections"
    
    configs = []
    if (utils_server.PROJECT_DIR / "config.yaml").exists():
        configs.append("config.yaml")
        
    sections = []
    if (utils_server.PROJECT_DIR / "cover.md").exists():
        sections.append("cover.md")
        
    if sections_dir.exists():
        sections.extend(sorted([f.name for f in sections_dir.glob("*.md")]))
        
    return {"configs": configs, "sections": sections}

@router.get("/api/images")
async def list_images():
    images_dir = utils_server.PROJECT_DIR / "images"
    if not images_dir.exists():
        return []
    return sorted([f.name for f in images_dir.glob("*") if f.suffix.lower() in [".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"]])

@router.get("/api/bib-data")
async def get_bib_data():
    project = Project(utils_server.PROJECT_DIR)
    return project.bib_data

@router.post("/api/bib-entry")
async def add_bib_entry(entry: BibEntry):
    bib_path = utils_server.PROJECT_DIR / "bibliography.yaml"
    data = {}
    if bib_path.exists():
        with open(bib_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    
    data[entry.id] = {
        "author": entry.author,
        "year": entry.year,
        "title": entry.title,
        "text": entry.text
    }
    
    with open(bib_path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True)
        
    return {"status": "ok"}

@router.get("/api/file/{filepath:path}")
async def get_file_by_path(filepath: str):
    path = (utils_server.PROJECT_DIR / filepath).resolve()
    # Security: Ensure path is within PROJECT_DIR
    if not str(path).startswith(str(utils_server.PROJECT_DIR.resolve())):
        raise HTTPException(status_code=403, detail="Path traversal not allowed")
    if not path.exists():
        raise HTTPException(status_code=404)
    return {"content": path.read_text(encoding="utf-8")}

@router.post("/api/file/{filepath:path}")
async def save_file_by_path(filepath: str, body: FileContent):
    path = (utils_server.PROJECT_DIR / filepath).resolve()
    # Security
    if not str(path).startswith(str(utils_server.PROJECT_DIR.resolve())):
        raise HTTPException(status_code=403, detail="Path traversal not allowed")
        
    path.parent.mkdir(parents=True, exist_ok=True)
        
    # Atomic write to prevent file corruption during auto-saves
    temp_path = path.with_suffix(path.suffix + '.tmp')
    try:
        temp_path.write_text(body.content, encoding="utf-8")
        os.replace(temp_path, path)
    except Exception as e:
        if temp_path.exists():
            temp_path.unlink()
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
        
    return {"status": "ok"}

@router.post("/api/build")
async def build_api(request: Request):
    try:
        body = await request.json()
    except:
        body = {}
        
    print(f"Glide API: [BUILD] Request received. Body: {body}. Project: {utils_server.PROJECT_DIR}")
    renderer = PDFRenderer()
    
    # Determine the target output path
    output_path_str = body.get("output_path")
    
    if output_path_str and output_path_str.strip():
        # User selected a path via Native Dialog
        output_path = Path(output_path_str).absolute()
        print(f"Glide API: [BUILD] Using user-selected path: {output_path}")
    else:
        # Default fallback to project folder
        output_path = (utils_server.PROJECT_DIR / "output.pdf").absolute()
        print(f"Glide API: [BUILD] Falling back to default path: {output_path}")
        
    try:
        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Glide API: [BUILD] Starting WeasyPrint render to: {output_path}")
        renderer.render_project(utils_server.PROJECT_DIR, output_path)
        
        if output_path.exists():
            print(f"Glide API: [BUILD] SUCCESS. File size: {output_path.stat().st_size} bytes")
            return {"status": "ok", "path": str(output_path)}
        else:
            raise Exception("File was not created after rendering")
            
    except Exception as e:
        print(f"Glide API: [BUILD] CRITICAL ERROR: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"PDF Build Failed: {str(e)}")

@router.get("/preview", response_class=HTMLResponse)
async def preview():
    try:
        # Use absolute path for utils_server.PROJECT_DIR to avoid any resolution issues
        absolute_project_dir = utils_server.PROJECT_DIR.resolve()
        project = Project(absolute_project_dir)
        env = get_template_env()
        return project.render_full_html(env, is_preview=True)
    except Exception as e:
        print(f"Glide API Error: Preview rendering failed: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/help")
async def get_help():
    doc_path = Path("docs/DOCUMENTATION.md")
    if not doc_path.exists():
        return {"html": "Documentation not found."}
    project = Project(utils_server.PROJECT_DIR)
    return {"html": project.markdown(doc_path.read_text(encoding="utf-8"))}

@router.get("/api/docs/config")
async def get_doc_config():
    p = Path("docs/CONFIG.md")
    project = Project(utils_server.PROJECT_DIR)
    return {"html": project.markdown(p.read_text(encoding="utf-8")) if p.exists() else "Not found."}

@router.get("/api/docs/design")
async def get_doc_design():
    p = Path("docs/DESIGN.md")
    project = Project(utils_server.PROJECT_DIR)
    return {"html": project.markdown(p.read_text(encoding="utf-8")) if p.exists() else "Not found."}

@router.get("/api/docs/tables")
async def get_doc_tables():
    p = Path("docs/TABLES.md")
    project = Project(utils_server.PROJECT_DIR)
    return {"html": project.markdown(p.read_text(encoding="utf-8")) if p.exists() else "Not found."}

@router.get("/api/shortcuts")
async def get_shortcuts():
    doc_path = Path("docs/SHORTCUTS.md")
    if not doc_path.exists():
        return {"html": "Shortcut file not found."}
    project = Project(utils_server.PROJECT_DIR)
    return {"html": project.markdown(doc_path.read_text(encoding="utf-8"))}

@router.get("/api/validate")
async def validate_api():
    project = Project(utils_server.PROJECT_DIR)
    errors = project.validate()
    return {"errors": errors}

@router.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    images_dir = utils_server.PROJECT_DIR / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = images_dir / file.filename
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    return {"status": "ok", "filename": file.filename}

@router.get("/images/{filename:path}")
async def serve_image(filename: str):
    # Force search ONLY inside the project's images folder
    path = (utils_server.PROJECT_DIR / "images" / filename).resolve()
    
    # Security: Ensure the resolved path is still inside the project dir
    if not str(path).startswith(str(utils_server.PROJECT_DIR.resolve())):
        print(f"Glide API: Security Block - Attempted to access outside project: {path}")
        raise HTTPException(status_code=403)
        
    print(f"Glide API: Serving image from {path}")
    if not path.exists():
        print(f"Glide API: Image NOT FOUND at {path}")
        raise HTTPException(status_code=404)
    return FileResponse(str(path))

@router.get("/api/assets/{path:path}")
async def serve_asset(path: str):
    full_path = (utils_server.PROJECT_DIR / path).resolve()
    print(f"Glide API: Serving asset {path} from {full_path}")
    if not full_path.exists():
        print(f"Glide API: Asset NOT FOUND at {full_path}")
        raise HTTPException(status_code=404)
    return FileResponse(str(full_path))
