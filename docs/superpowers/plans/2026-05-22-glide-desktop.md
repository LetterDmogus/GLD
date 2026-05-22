# Glide Desktop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the desktop application for Glide, transitioning from a CLI/browser-based tool to a native-feeling Linux application with a Dashboard, custom `.gld` file support, and an AppImage packaging strategy.

**Architecture:** A hybrid WebView approach using FastAPI as the local backend and `pywebview` for the frontend window. The app introduces a new `.gld` file format (ZIP archives) managed by a backend package handler, while still supporting legacy directory-based projects.

**Tech Stack:** Python 3.12+, FastAPI, pywebview, pytest, shutil/zipfile.

---

## Task 1: `.gld` Package Management Module

**Files:**
- Create: `src/gld_next/package.py`
- Test: `tests/test_package.py` (Create tests directory if needed)

- [ ] **Step 1: Write the failing tests for package/unpack**

```python
import os
from pathlib import Path
from src.gld_next.package import pack_project, unpack_project

def test_pack_and_unpack_project(tmp_path):
    # Setup dummy project folder
    project_dir = tmp_path / "my_project"
    project_dir.mkdir()
    (project_dir / "config.yaml").write_text("title: Test")
    
    # Target .gld file and unpack destination
    gld_file = tmp_path / "my_project.gld"
    unpack_dir = tmp_path / "unpacked_project"
    
    # Action: Pack
    pack_project(project_dir, gld_file)
    assert gld_file.exists()
    
    # Action: Unpack
    unpack_project(gld_file, unpack_dir)
    assert (unpack_dir / "config.yaml").exists()
    assert (unpack_dir / "config.yaml").read_text() == "title: Test"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_package.py -v`
Expected: FAIL (ModuleNotFoundError or function not defined)

- [ ] **Step 3: Write minimal implementation**

```python
import shutil
import zipfile
from pathlib import Path

def pack_project(source_dir: Path | str, target_gld_file: Path | str) -> Path:
    """Compresses a project directory into a .gld file (ZIP)."""
    source_dir = Path(source_dir)
    target_gld_file = Path(target_gld_file)
    
    # Ensure parent dir exists
    target_gld_file.parent.mkdir(parents=True, exist_ok=True)
    
    # shutil.make_archive adds .zip extension automatically if format is zip,
    # so we create a temp zip then rename to .gld
    temp_zip = target_gld_file.with_suffix(".zip")
    shutil.make_archive(str(target_gld_file.with_suffix("")), 'zip', source_dir)
    
    if temp_zip.exists():
        temp_zip.rename(target_gld_file)
        
    return target_gld_file

def unpack_project(source_gld_file: Path | str, extract_dir: Path | str) -> Path:
    """Extracts a .gld file into a target directory."""
    source_gld_file = Path(source_gld_file)
    extract_dir = Path(extract_dir)
    
    extract_dir.mkdir(parents=True, exist_ok=True)
    
    with zipfile.ZipFile(source_gld_file, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
        
    return extract_dir
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_package.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/gld_next/package.py tests/test_package.py
git commit -m "feat: add pack and unpack utilities for .gld files"
```

---

## Task 2: Dashboard API Endpoints

**Files:**
- Modify: `src/gld_next/server.py`

- [ ] **Step 1: Write the failing tests for API**

Create `tests/test_server_api.py`:
```python
from fastapi.testclient import TestClient
from src.gld_next.server import app

client = TestClient(app)

def test_get_projects_list():
    response = client.get("/api/dashboard/projects")
    assert response.status_code == 200
    assert "projects" in response.json()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_server_api.py -v`
Expected: FAIL (404 Not Found)

- [ ] **Step 3: Write minimal implementation**

Modify `src/gld_next/server.py`:
```python
# Add this endpoint
@app.get("/api/dashboard/projects")
async def list_dashboard_projects():
    # Basic implementation: list .gld files in 'projects/'
    projects_dir = Path("projects")
    projects_dir.mkdir(exist_ok=True)
    
    gld_files = list(projects_dir.glob("*.gld"))
    project_list = [{"name": f.name, "path": str(f)} for f in gld_files]
    
    return {"projects": project_list}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_server_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/gld_next/server.py tests/test_server_api.py
git commit -m "feat: add dashboard api endpoint for listing projects"
```

---

## Task 3: Desktop Entry Wrapper (`glide_gui.py`)

**Files:**
- Create: `glide_gui.py`

- [ ] **Step 1: Implement Dynamic Port and Threading Logic**

We don't easily unit test the GUI opening, so we implement the startup script.
Create `glide_gui.py`:

```python
import socket
import threading
import webview
import uvicorn
from src.gld_next.server import app

def get_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def run_server(port: int):
    # Run uvicorn server in a separate thread
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="error")

def main():
    port = get_free_port()
    
    # Start server thread
    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()
    
    # Create window
    url = f"http://127.0.0.1:{port}"
    window = webview.create_window("Glide Desktop", url, width=1024, height=768)
    
    # Blocking call to start GUI loop. Server thread closes when GUI exits due to daemon=True
    webview.start()

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Manual Verification**

Run: `python3 glide_gui.py`
Expected: A native window opens showing the IDE (or a 404/blank page if the root endpoint isn't adapted for the dashboard yet, but the window should appear and the port should be dynamic). Close the window, verify terminal prompt returns.

- [ ] **Step 3: Commit**

```bash
git add glide_gui.py
git commit -m "feat: add pywebview desktop wrapper with dynamic port"
```

---

## Task 4: Dashboard UI (Root Endpoint Update)

**Files:**
- Modify: `src/gld_next/server.py`

- [ ] **Step 1: Update Root Endpoint to Serve Dashboard HTML**

Update `src/gld_next/server.py` to intercept the root `/` request.
Find the `index()` function and modify it:

```python
# In src/gld_next/server.py

# Add a simple dashboard HTML string (a full implementation would be a template)
DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head><title>Glide Dashboard</title></head>
<body>
  <h1>Glide Projects</h1>
  <div id="project-list">Loading...</div>
  <script>
    fetch('/api/dashboard/projects')
      .then(r => r.json())
      .then(data => {
        const list = document.getElementById('project-list');
        list.innerHTML = data.projects.map(p => `<div>📄 ${p.name}</div>`).join('');
      });
  </script>
</body>
</html>
"""

# Modify root to show dashboard. Move the IDE to /editor.
@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return DASHBOARD_HTML

@app.get("/editor", response_class=HTMLResponse)
async def editor_index():
    # Return the existing IDE HTML here
    return r"""<!DOCTYPE html>... (existing IDE HTML code)"""
```
*(Note: To keep this plan concise, the full IDE HTML block from the existing codebase should be moved to the `/editor` route.)*

- [ ] **Step 2: Manual Verification**

Run: `python3 glide_gui.py`
Expected: The app opens showing the "Glide Dashboard" title and a "Loading..." text that resolves to the list of `.gld` files.

- [ ] **Step 3: Commit**

```bash
git add src/gld_next/server.py
git commit -m "feat: serve dashboard at root and move editor to /editor"
```
