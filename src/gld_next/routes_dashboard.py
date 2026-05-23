import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, UploadFile, File
from .package import unpack_project
from .utils_server import set_project_dir, OPEN_TEMP_DIRS, cleanup_temp_dirs

router = APIRouter(prefix="/api/dashboard")

class ExportRequest(BaseModel):
    target_path: Optional[str] = None

def get_projects_dir():
    base_dir = Path(__file__).parent.parent.parent.resolve()
    return base_dir / "projects"

@router.get("/projects")
async def list_dashboard_projects():
    # List both .gld files and folders in 'projects/'
    # Use absolute path to avoid ambiguity in desktop environments
    projects_dir = get_projects_dir()
    projects_dir.mkdir(exist_ok=True)
    
    print(f"Glide API: Listing projects in {projects_dir}")
    project_list = []
    
    # Check for .gld files
    for f in projects_dir.glob("*.gld"):
        project_list.append({"name": f.name, "type": "gld", "path": str(f)})
        
    # Check for folders (excluding hidden ones)
    for d in projects_dir.iterdir():
        if d.is_dir() and not d.name.startswith("."):
            project_list.append({"name": d.name, "type": "folder", "path": str(d)})
            
    return {"projects": project_list}

@router.post("/open/{name}")
async def open_project(name: str):
    projects_dir = get_projects_dir()
    # Sanitize name to prevent path traversal
    safe_name = Path(name).name
    project_path = projects_dir / safe_name
    
    if not project_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
        
    # Clean up previous temp projects before opening a new one
    cleanup_temp_dirs()
    
    if project_path.is_dir():
        # Folder-First: Use the directory directly
        set_project_dir(project_path)
        return {"status": "ok", "redirect": "/editor"}
    elif project_path.suffix == ".gld":
        # Support legacy .gld files by unpacking to a temporary directory
        temp_dir = Path(tempfile.mkdtemp(prefix="glide_proj_"))
        OPEN_TEMP_DIRS.append(temp_dir)
        try:
            unpack_project(project_path, temp_dir)
            set_project_dir(temp_dir)
            return {"status": "ok", "redirect": "/editor"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to unpack project: {str(e)}")
    else:
        raise HTTPException(status_code=400, detail="Unsupported project format")

@router.post("/import")
async def import_project(file: UploadFile = File(...)):
    if not file.filename.endswith(".gld"):
        raise HTTPException(status_code=400, detail="Only .gld files are supported")

    projects_dir = get_projects_dir()
    projects_dir.mkdir(exist_ok=True)

    # Use a temp file for the uploaded .gld
    with tempfile.NamedTemporaryFile(suffix=".gld", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = Path(tmp.name)

    try:
        project_name = Path(file.filename).stem
        target_dir = projects_dir / project_name
        
        # If directory exists, find a unique name
        counter = 1
        while target_dir.exists():
            target_dir = projects_dir / f"{project_name}_{counter}"
            counter += 1

        unpack_project(tmp_path, target_dir)
        return {"status": "ok", "name": target_dir.name}
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

@router.post("/create")
async def create_project(body: dict):
    name = body.get("name")
    if not name:
        raise HTTPException(status_code=400, detail="Project name is required")
    
    # Sanitize name
    safe_name = Path(name).name
    projects_dir = get_projects_dir()
    target_dir = projects_dir / safe_name
    
    if target_dir.exists():
        raise HTTPException(status_code=400, detail="Project already exists")
    
    # Initialize standard structure
    target_dir.mkdir(parents=True)
    (target_dir / "sections").mkdir()
    (target_dir / "images").mkdir()
    
    # Create sample config
    with open(target_dir / "config.yaml", "w") as f:
        f.write(f"title: \"{name}\"\nauthor: \"Author\"\n")
        
    # Create sample section
    with open(target_dir / "sections" / "01-pendahuluan.md", "w") as f:
        f.write("# Introduction\n\nWelcome to your new Glide project.")
        
    return {"status": "ok", "name": safe_name}

@router.post("/export/{name}")
async def export_project(name: str, body: ExportRequest = None):
    projects_dir = get_projects_dir()
    safe_name = Path(name).name
    project_path = projects_dir / safe_name

    if not project_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")

    if body and body.target_path:
        target_gld_path = Path(body.target_path)
    else:
        target_gld_path = projects_dir / f"{name}.gld"
    
    # Ensure target_gld_path ends with .gld
    if not str(target_gld_path).lower().endswith(".gld"):
        target_gld_path = target_gld_path.with_suffix(".gld")

    from .package import pack_project
    pack_project(project_path, target_gld_path)

    return {"status": "ok", "path": str(target_gld_path)}

@router.delete("/delete/{name}")
async def delete_project(name: str):
    projects_dir = get_projects_dir()
    trash_dir = projects_dir / ".trash"
    trash_dir.mkdir(exist_ok=True)
    
    safe_name = Path(name).name
    target_path = projects_dir / safe_name
    
    if not target_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    trash_path = trash_dir / f"{safe_name}_{timestamp}"
    
    try:
        shutil.move(str(target_path), str(trash_path))
        return {"status": "ok", "message": f"Moved to trash: {trash_path.name}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to move to trash: {str(e)}")

@router.post("/rename")
async def rename_item(body: dict):
    old_rel_path = body.get("old_path")
    new_rel_path = body.get("new_path")
    
    if not old_rel_path or not new_rel_path:
        raise HTTPException(status_code=400, detail="old_path and new_path are required")
        
    projects_dir = get_projects_dir()
    old_path = (projects_dir / old_rel_path).resolve()
    new_path = (projects_dir / new_rel_path).resolve()
    
    # Security: Ensure paths are within projects_dir
    if not str(old_path).startswith(str(projects_dir)) or not str(new_path).startswith(str(projects_dir)):
        raise HTTPException(status_code=403, detail="Path traversal not allowed")

    if not old_path.exists():
        raise HTTPException(status_code=404, detail="Item not found")
    
    if new_path.exists():
        raise HTTPException(status_code=400, detail="Target already exists")

    old_path.rename(new_path)
    return {"status": "ok"}

@router.delete("/delete-item")
async def delete_item(path: str):
    projects_dir = get_projects_dir()
    trash_dir = projects_dir / ".trash"
    trash_dir.mkdir(exist_ok=True)
    
    target_path = (projects_dir / path).resolve()
    
    if not str(target_path).startswith(str(projects_dir)):
        raise HTTPException(status_code=403, detail="Path traversal not allowed")

    if not target_path.exists():
        raise HTTPException(status_code=404, detail="Item not found")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = target_path.name
    trash_path = trash_dir / f"{safe_name}_{timestamp}"
    
    try:
        shutil.move(str(target_path), str(trash_path))
        return {"status": "ok", "message": f"Moved to trash: {trash_path.name}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to move to trash: {str(e)}")

@router.post("/upload-item")
async def upload_item(target_path: str, file: UploadFile = File(...)):
    projects_dir = get_projects_dir()
    dest_dir = (projects_dir / target_path).resolve()
    
    if not str(dest_dir).startswith(str(projects_dir)):
        raise HTTPException(status_code=403, detail="Path traversal not allowed")

    if not dest_dir.exists() or not dest_dir.is_dir():
        raise HTTPException(status_code=400, detail="Target must be an existing directory")

    file_path = dest_dir / file.filename
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    return {"status": "ok", "filename": file.filename}

@router.post("/create-item")
async def create_item(body: dict):
    parent_rel_path = body.get("parent_path", "")
    name = body.get("name")
    is_folder = body.get("is_folder", False)
    
    if not name:
        raise HTTPException(status_code=400, detail="Name is required")
        
    projects_dir = get_projects_dir()
    parent_path = (projects_dir / parent_rel_path).resolve()
    new_path = (parent_path / name).resolve()
    
    # Security: Ensure path is within projects_dir
    if not str(new_path).startswith(str(projects_dir)):
        raise HTTPException(status_code=403, detail="Path traversal not allowed")

    if new_path.exists():
        raise HTTPException(status_code=400, detail="Item already exists")

    if is_folder:
        new_path.mkdir(parents=True)
    else:
        new_path.touch()
        
    return {"status": "ok"}

@router.get("/tree")
async def get_file_tree():
    def build_tree(path: Path):
        name = path.name
        if path.is_dir():
            return {
                "name": name,
                "type": "folder",
                "path": str(path.relative_to(get_projects_dir())),
                "children": sorted([build_tree(p) for p in path.iterdir()], key=lambda x: (x["type"] != "folder", x["name"]))
            }
        return {
            "name": name,
            "type": "file",
            "path": str(path.relative_to(get_projects_dir()))
        }
    return build_tree(get_projects_dir())
