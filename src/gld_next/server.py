from __future__ import annotations
import uvicorn
import traceback
from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from starlette.exceptions import HTTPException as StarletteHTTPException
from .utils_server import set_project_dir, cleanup_temp_dirs
from .routes_dashboard import router as dashboard_router
from .routes_editor import router as editor_router

app = FastAPI()
app.include_router(dashboard_router)
app.include_router(editor_router)

STATIC_DIR: Path = Path(__file__).parent / "static"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Don't handle HTTPExceptions, let FastAPI handle them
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
async def dashboard():
    DASHBOARD_HTML = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Glide Dashboard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <script src="/static/libs/lucide/lucide.min.js"></script>
        <style>
            body { font-family: sans-serif; background: #191a21; color: #f8f8f2; padding: 40px; touch-action: pan-x pan-y; }
            .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; }
            .project-card { background: #282a36; padding: 20px; border-radius: 8px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; border: 1px solid #44475a; }
            .project-card:hover { border-color: #6272a4; }
            .project-actions { display: flex; gap: 10px; align-items: center; }
            button { background: #50fa7b; color: #282a36; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; font-weight: bold; display: flex; align-items: center; gap: 8px; font-size: 13px; }
            button:hover { background: #8be9fd; }
            button.secondary { background: #44475a; color: #f8f8f2; }
            button.danger { background: #ff5555; color: white; padding: 8px; }
            button i, .project-card i { width: 14px; height: 14px; }
            #import-input { display: none; }

            /* Modal Styles */
            #create-modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.7); }
            .modal-content { background-color: #282a36; margin: 10% auto; padding: 30px; border: 1px solid #44475a; width: 90%; max-width: 400px; border-radius: 8px; position: relative; }
            .modal-header { margin-bottom: 20px; }
            .modal-header h2 { margin: 0; font-size: 18px; }
            .form-group { margin-bottom: 20px; }
            .form-group label { display: block; margin-bottom: 8px; font-size: 13px; color: #6272a4; }
            .form-group input[type="text"] { width: 100%; padding: 10px; background: #191a21; border: 1px solid #44475a; color: #f8f8f2; border-radius: 4px; box-sizing: border-box; }
            .form-group input[type="text"]:focus { border-color: #8be9fd; outline: none; }
            .checkbox-group { display: flex; align-items: center; gap: 10px; font-size: 13px; cursor: pointer; }
            .checkbox-group input { cursor: pointer; }
            .modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 30px; }
        </style>
    </head>
    <body>
      <div id="create-modal">
          <div class="modal-content">
              <div class="modal-header">
                  <h2>Create New Project</h2>
              </div>
              <div class="form-group">
                  <label for="project-name">Project Name</label>
                  <input type="text" id="project-name" placeholder="e.g. My Awesome Project">
              </div>
              <div class="form-group">
                  <label class="checkbox-group">
                      <input type="checkbox" id="agent-boost"> Enable Agent Boost
                  </label>
              </div>
              <div class="modal-actions">
                  <button class="secondary" onclick="closeCreateModal()">Cancel</button>
                  <button onclick="submitCreateProject()">Create Project</button>
              </div>
          </div>
      </div>

      <div class="header">
          <h1>Glide Projects</h1>
          <div class="project-actions">
              <button onclick="openCreateModal()"><i data-lucide="plus"></i> Create Project</button>
              <input type="file" id="import-input" accept=".gld" onchange="importProject(this)">
              <button class="secondary" onclick="document.getElementById('import-input').click()"><i data-lucide="upload"></i> Import .gld</button>
          </div>
      </div>
      <div id="project-list">Loading...</div>
      <script>
        function openCreateModal() {
            document.getElementById('project-name').value = '';
            document.getElementById('agent-boost').checked = false;
            document.getElementById('create-modal').style.display = 'block';
            document.getElementById('project-name').focus();
        }

        function closeCreateModal() {
            document.getElementById('create-modal').style.display = 'none';
        }

        function submitCreateProject() {
            const name = document.getElementById('project-name').value;
            const agentBoost = document.getElementById('agent-boost').checked;
            if (!name) return;
            
            fetch('/api/dashboard/create', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, agent_boost: agentBoost })
            })
            .then(r => r.json())
            .then(data => {
                if (data.status === 'ok') {
                    closeCreateModal();
                    loadProjects();
                } else {
                    alert(data.detail || "Error creating project");
                }
            });
        }

        // Listen for Enter key in modal
        document.getElementById('project-name').addEventListener('keydown', (e) => {
            if (e.key === 'Enter') submitCreateProject();
            if (e.key === 'Escape') closeCreateModal();
        });

        function deleteProject(name) {
            if (!confirm(`Are you sure you want to delete "${name}"? This action cannot be undone.`)) return;
            
            fetch('/api/dashboard/delete/' + name, { method: 'DELETE' })
            .then(r => r.json())
            .then(data => {
                if (data.status === 'ok') loadProjects();
                else alert(data.detail || "Error deleting project");
            });
        }

        function openProject(name) {
            fetch('/api/dashboard/open/' + name, { method: 'POST' })
                .then(r => r.json())
                .then(data => {
                    if (data.redirect) window.location.href = data.redirect;
                    else alert(data.detail || "Error opening project");
                });
        }

        async function exportProject(name) {
            let targetPath = null;
            console.log("Glide Dashboard: Exporting project:", name);
            if (window.pywebview && window.pywebview.api && typeof window.pywebview.api.save_as_dialog === 'function') {
                console.log("Glide Dashboard: Pywebview API found, opening dialog...");
                targetPath = await window.pywebview.api.save_as_dialog("Export Project", ["GLD files (*.gld)", "All files (*.*)"], name + '.gld');
                console.log("Glide Dashboard: Dialog result:", targetPath);
                if (!targetPath) return; // User cancelled
            }
            
            fetch('/api/dashboard/export/' + name, { 
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ target_path: targetPath })
            })
            .then(r => r.json())
            .then(data => {
                if (data.status === 'ok') {
                    alert('Project exported to: ' + data.path);
                    loadProjects();
                } else {
                    alert(data.detail || "Error exporting project");
                }
            });
        }

        function importProject(input) {
            if (!input.files || input.files.length === 0) return;
            const file = input.files[0];
            const formData = new FormData();
            formData.append('file', file);

            fetch('/api/dashboard/import', { method: 'POST', body: formData })
                .then(r => r.json())
                .then(data => {
                    if (data.status === 'ok') {
                        alert('Project imported: ' + data.name);
                        loadProjects();
                    } else {
                        alert(data.detail || "Error importing project");
                    }
                    input.value = '';
                });
        }

        function loadProjects() {
            fetch('/api/dashboard/projects')
              .then(r => r.json())
              .then(data => {
                const list = document.getElementById('project-list');
                list.innerHTML = data.projects.map(p => `
                    <div class="project-card">
                        <div style="display: flex; align-items: center; gap: 12px;">
                            <i data-lucide="${p.type === 'folder' ? 'folder' : 'file-text'}"></i>
                            <span>${p.name}</span>
                        </div>
                        <div class="project-actions">
                            ${p.type === 'folder' ? `<button class="secondary" onclick="exportProject('${p.name}')"><i data-lucide="package"></i> Export</button>` : ''}
                            <button class="secondary" onclick="openProject('${p.name}')"><i data-lucide="external-link"></i> Open</button>
                            <button class="danger" onclick="deleteProject('${p.name}')"><i data-lucide="trash-2"></i></button>
                        </div>
                    </div>
                `).join('');
                lucide.createIcons();
              });
        }

        loadProjects();
        lucide.createIcons();
      </script>
    </body>
    </html>
    """
    return DASHBOARD_HTML


@app.get("/editor", response_class=HTMLResponse)
async def editor_index():
    return r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>GLIDE NEXT - IDE</title>
    <!-- CodeMirror Local -->
    <link rel="stylesheet" href="/static/libs/codemirror/codemirror.min.css">
    <link rel="stylesheet" href="/static/libs/codemirror/theme/dracula.min.css">
    <script src="/static/libs/codemirror/codemirror.min.js"></script>
    <script src="/static/libs/codemirror/mode/markdown.min.js"></script>
    <script src="/static/libs/codemirror/mode/yaml.min.js"></script>
    <script src="/static/libs/codemirror/mode/yaml-frontmatter.min.js"></script>

    <!-- Lucide Icons Local -->
    <script src="/static/libs/lucide/lucide.min.js"></script>

    <style>
        :root {
            --bg-color: #282a36;
            --sidebar-width: 280px;
            --toolbar-height: 50px;
            --accent-color: #6272a4;
            --text-color: #f8f8f2;
        }
        body, html { margin: 0; height: 100%; overflow: hidden; background: var(--bg-color); color: var(--text-color); font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; touch-action: pan-x pan-y; }

        #app { display: flex; flex-direction: column; height: 100%; }
        #toolbar { height: var(--toolbar-height); background: #191a21; display: flex; align-items: center; padding: 0 10px; border-bottom: 1px solid #44475a; justify-content: space-between; flex-shrink: 0; }
        
        .btn-group { display: flex; align-items: center; gap: 5px; }
        
        .btn { 
            background: transparent; 
            color: #ccc; 
            border: none; 
            padding: 8px; 
            cursor: pointer; 
            border-radius: 4px; 
            font-size: 13px; 
            display: flex; 
            align-items: center; 
            justify-content: center;
            transition: all 0.2s;
        }
        .btn:hover { background: #333; color: white; }
        .btn i { width: 14px; height: 14px; stroke-width: 2.5px; }
        
        .btn-primary { color: #50fa7b; }
        .btn-primary:hover { background: #50fa7b; color: #282a36; }
        
        /* Overlay to fix resizing over iframe */
        #resize-overlay {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 9999;
            cursor: col-resize;
        }
        
        .logo { font-weight: bold; color: #ff79c6; cursor: pointer; margin-left: 10px; font-size: 14px; letter-spacing: 1px; }
        .logo span { color: #f1fa8c; }
        
        #main { display: flex; flex: 1; overflow: hidden; width: 100%; }
        
        /* Resizer Bars */
        .resizer {
            width: 12px;
            margin: 0 -4px;
            cursor: col-resize;
            background: transparent;
            flex-shrink: 0;
            z-index: 20;
            position: relative;
        }
        .resizer::after {
            content: "";
            position: absolute;
            top: 0; left: 4px; width: 4px; height: 100%;
            background: #191a21;
            transition: background 0.2s;
        }
        .resizer:hover::after, .resizer.dragging::after {
            background: #8be9fd;
        }

        #sidebar { width: var(--sidebar-width); background: #21222c; border-right: 1px solid #44475a; display: flex; flex-direction: column; flex-shrink: 0; }
        #sidebar .section-title { padding: 15px 15px 5px 15px; margin: 0; font-size: 11px; text-transform: uppercase; color: #6272a4; letter-spacing: 1px; }
        
        .scroll-area { flex: 1; overflow-y: auto; }
        .file-list { flex: 1; overflow-y: auto; }
        .tree-item {
            padding: 4px 8px;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 13px;
            color: #ccc;
            user-select: none;
        }
        .tree-item:hover { background: #2a2d2e; color: #fff; }
        .tree-item i { width: 12px; height: 12px; flex-shrink: 0; }
        .tree-item i[data-lucide="chevron-right"], .tree-item i[data-lucide="chevron-down"] { color: #888; }
        .tree-item.active { background: #37373d; color: #fff; border-left: 2px solid #8be9fd; }
        .file-item { padding: 8px 15px; cursor: pointer; border-left: 3px solid transparent; font-size: 13px; display: flex; align-items: center; }
        .file-item.active { background: #44475a; border-left-color: #8be9fd; }
        
        #editor-pane { width: 35%; display: flex; flex-direction: column; position: relative; flex-shrink: 0; }
        #editor-container { flex: 1; display: flex; overflow: hidden; position: relative; }
        .CodeMirror { flex: 1; height: 100% !important; font-size: 14px; }

        #image-preview-pane {
            display: none;
            flex: 1;
            justify-content: center;
            align-items: center;
            background: #1e1e1e;
            background-image: 
                linear-gradient(45deg, #252525 25%, transparent 25%), 
                linear-gradient(-45deg, #252525 25%, transparent 25%), 
                linear-gradient(45deg, transparent 75%, #252525 75%), 
                linear-gradient(-45deg, transparent 75%, #252525 75%);
            background-size: 20px 20px;
            background-position: 0 0, 0 10px, 10px 10px, 10px 0;
            overflow: auto;
        }
        #image-preview { max-width: 90%; max-height: 90%; object-fit: contain; box-shadow: 0 0 20px rgba(0,0,0,0.5); }

        #bib-snippet-panel {
            display: none;
            width: 200px;
            background: #252526;
            border-left: 1px solid #44475a;
            padding: 15px;
            flex-shrink: 0;
            overflow-y: auto;
        }
        .snippet-btn {
            background: #44475a;
            color: #f8f8f2;
            border: none;
            padding: 10px;
            margin-bottom: 10px;
            width: 100%;
            text-align: left;
            cursor: pointer;
            border-radius: 4px;
            font-size: 12px;
            transition: background 0.2s;
        }
        .snippet-btn:hover { background: #6272a4; }

        #preview-pane { flex: 1; background: #525659; position: relative; overflow: hidden; min-width: 200px; }        #preview-iframe { width: 100%; height: 100%; border: none; }
        .image-thumb { width: 100%; aspect-ratio: 1; object-fit: cover; border-radius: 4px; cursor: pointer; border: 2px solid transparent; }
        .image-thumb:hover { border-color: #8be9fd; }
        
        .status-bar { height: 25px; background: #191a21; font-size: 11px; display: flex; align-items: center; padding: 0 10px; color: #6272a4; flex-shrink: 0; }
        
        #tab-bar {
            height: 35px;
            background: #252526;
            display: flex;
            overflow-x: auto;
            border-bottom: 1px solid #1e1e1e;
        }
        .tab {
            padding: 0 10px;
            height: 100%;
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 12px;
            color: #969696;
            background: #2d2d2d;
            border-right: 1px solid #1e1e1e;
            cursor: pointer;
            white-space: nowrap;
            user-select: none;
        }
        .tab.active { background: #1e1e1e; color: #fff; }
        .tab.preview .tab-title { font-style: italic; }
        .tab .close-tab { width: 12px; height: 12px; opacity: 0; }
        .tab:hover .close-tab { opacity: 1; }

        .btn-icon { padding: 4px; border-radius: 4px; color: #6272a4; }
        .btn-icon:hover { color: #8be9fd; background: #2d2d2d; }
        .btn-icon i { width: 12px !important; height: 12px !important; }

        input, textarea { outline: none; }

        /* Context Menu Styles */
        .context-menu {
            display: none;
            position: absolute;
            background: #21222c;
            border: 1px solid #44475a;
            border-radius: 4px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.4);
            z-index: 10000;
            padding: 5px 0;
            min-width: 150px;
        }
        .menu-item {
            padding: 6px 12px;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 12px;
            color: #ccc;
        }
        .menu-item:hover { background: #44475a; color: #fff; }
        .menu-item i { width: 12px; height: 12px; }

        /* Modal Styles */
        #help-modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.7); }
        .modal-content { background-color: #282a36; margin: 5% auto; padding: 20px; border: 1px solid #44475a; width: 80%; max-width: 900px; border-radius: 8px; max-height: 85vh; overflow-y: auto; position: relative; }
        .close { color: #6272a4; float: right; font-size: 28px; font-weight: bold; cursor: pointer; }
        .close:hover { color: #ff79c6; }

        /* Build Overlay */
        #build-overlay {
            display: none;
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0, 0, 0, 0.85);
            z-index: 999999;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: #f8f8f2;
            backdrop-filter: blur(5px);
        }
        .spinner {
            width: 50px; height: 50px;
            border: 5px solid #44475a;
            border-top: 5px solid #ff79c6;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin-bottom: 20px;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .build-text { font-size: 18px; font-weight: bold; letter-spacing: 1px; }
        .build-subtext { font-size: 12px; color: #6272a4; margin-top: 10px; }
    </style>
</head>
<body>
    <div id="build-overlay">
        <div class="spinner"></div>
        <div class="build-text">GENERATING PDF DOCUMENT</div>
        <div id="build-progress" class="build-subtext">Initializing WeasyPrint Engine...</div>
    </div>
    <div id="help-modal">
        <div class="modal-content">
            <span class="close" onclick="closeHelp()">&times;</span>
            <div id="help-content" class="help-body"></div>
        </div>
    </div>
    <div id="resize-overlay"></div>
    <div id="app">
        <div id="toolbar">
            <div class="btn-group">
                <button class="btn" onclick="window.location.href='/'" title="Back to Dashboard"><i data-lucide="arrow-left"></i></button>
                <button class="btn" onclick="toggleSidebar()" title="Toggle Sidebar"><i data-lucide="panel-left"></i></button>
                <div class="logo" onclick="location.reload()">GLIDE <span>NEXT</span></div>
            </div>
            <div class="btn-group">
                <span id="save-status" style="font-size: 11px; margin-right: 10px; color: #6272a4;"></span>
                <button class="btn" onclick="openHelp()" title="Documentation"><i data-lucide="help-circle"></i></button>
                <button class="btn" onclick="openShortcuts()" title="Keyboard Shortcuts"><i data-lucide="keyboard"></i></button>
                <button class="btn" onclick="openThemeRef()" title="Theming Guide"><i data-lucide="palette"></i></button>
                <button class="btn" onclick="createNewSection()" title="New Section"><i data-lucide="plus-square"></i></button>
                <button class="btn btn-primary" onclick="buildPDF()" title="Build PDF Document"><i data-lucide="rocket"></i></button>
            </div>
        </div>
        <div id="main">
            <div id="sidebar">
                <div class="section-title" style="display: flex; justify-content: space-between; align-items: center;">
                    <span>Explorer</span>
                    <div style="display: flex; gap: 2px;">
                        <button class="btn btn-icon" onclick="window.treeManager.load()" title="Refresh Explorer"><i data-lucide="rotate-cw"></i></button>
                        <button class="btn btn-icon" onclick="window.treeManager.createItem('', false)" title="New File"><i data-lucide="file-plus"></i></button>
                        <button class="btn btn-icon" onclick="window.treeManager.createItem('', true)" title="New Folder"><i data-lucide="folder-plus"></i></button>
                    </div>
                </div>
                <div class="file-list scroll-area" id="file-list"></div>
                <input type="file" id="context-upload-input" style="display: none">
            </div>
            <div class="resizer" id="resizer-left"></div>

            <div id="editor-pane">
                <div id="tab-bar"></div>
                <div id="editor-container">
                    <div id="image-preview-pane">
                        <img id="image-preview" src="" alt="Preview">
                    </div>
                    <textarea id="editor"></textarea>
                    <div id="bib-snippet-panel">
                        <h4 style="margin-top:0; font-size: 11px; text-transform: uppercase; color: #6272a4;">Bib Snippets</h4>
                        <button class="snippet-btn" onclick="insertBibTemplate('Book')"><i data-lucide="book" style="width:12px; margin-right:5px"></i> Book</button>
                        <button class="snippet-btn" onclick="insertBibTemplate('Web')"><i data-lucide="globe" style="width:12px; margin-right:5px"></i> Website</button>
                        <button class="snippet-btn" onclick="insertBibTemplate('Journal')"><i data-lucide="file-text" style="width:12px; margin-right:5px"></i> Journal</button>
                    </div>
                </div>
            </div>

            <div class="resizer" id="resizer-right"></div>

            <div id="preview-pane">
                <iframe id="preview-iframe" src="/preview"></iframe>
            </div>
        </div>
        <div class="status-bar" style="justify-content: space-between;">
            <div>Editing: <span id="active-filename" style="margin-left: 5px; color: #f8f8f2;">None</span></div>
            <div id="health-indicator" style="cursor: pointer; padding: 0 10px;" onclick="runValidation()">🛡️ Project Health: Checking...</div>
        </div>
    </div>

    <script>
        class ContextMenu {
            constructor() {
                this.menu = document.createElement('div');
                this.menu.id = 'context-menu';
                this.menu.className = 'context-menu';
                document.body.appendChild(this.menu);
                document.addEventListener('click', () => this.hide());
                document.addEventListener('contextmenu', (e) => {
                    if (!e.target.closest('.tree-item')) this.hide();
                });
            }
            show(e, items) {
                e.preventDefault();
                this.menu.style.left = e.pageX + 'px';
                this.menu.style.top = e.pageY + 'px';
                this.menu.style.display = 'block';
                this.menu.innerHTML = items.map(item => `
                    <div class="menu-item" onclick="${item.action}">
                        <i data-lucide="${item.icon}"></i>
                        <span>${item.label}</span>
                    </div>
                `).join('');
                lucide.createIcons();
            }
            hide() { this.menu.style.display = 'none'; }
        }

        class TabManager {
            constructor() {
                this.tabs = []; // { path, isPreview, isModified }
                this.activeTab = null;
            }

            openTab(path, isPreview = true) {
                let tab = this.tabs.find(t => t.path === path);
                if (!tab) {
                    if (isPreview) {
                        // Replace existing preview tab if any
                        const prevIdx = this.tabs.findIndex(t => t.isPreview);
                        if (prevIdx !== -1) this.tabs.splice(prevIdx, 1);
                    }
                    tab = { path, isPreview, isModified: false };
                    this.tabs.push(tab);
                } else if (!isPreview) {
                    tab.isPreview = false;
                }
                this.activeTab = tab;
                this.renderTabs();
                this.loadFile(path);
            }

            makePermanent(path) {
                let tab = this.tabs.find(t => t.path === path);
                if (tab) {
                    tab.isPreview = false;
                    this.renderTabs();
                }
            }

            closeTab(path) {
                const idx = this.tabs.findIndex(t => t.path === path);
                if (idx !== -1) {
                    const closedTab = this.tabs[idx];
                    this.tabs.splice(idx, 1);
                    if (this.activeTab === closedTab) {
                        if (this.tabs.length > 0) {
                            const nextTab = this.tabs[Math.max(0, idx - 1)];
                            this.openTab(nextTab.path, nextTab.isPreview);
                        } else {
                            this.activeTab = null;
                            activeFile = null;
                            document.getElementById('active-filename').innerText = 'None';
                            editor.setValue('');
                            document.querySelectorAll('.file-item').forEach(el => el.classList.remove('active'));
                        }
                    }
                    this.renderTabs();
                }
            }

            renderTabs() {
                const container = document.getElementById('tab-bar');
                container.innerHTML = this.tabs.map(t => `
                    <div class="tab ${t === this.activeTab ? 'active' : ''} ${t.isPreview ? 'preview' : ''}" 
                         onclick="tabManager.openTab('${t.path}', false)" 
                         ondblclick="tabManager.makePermanent('${t.path}')">
                        <span class="tab-title">${t.path.split('/').pop()}</span>
                        <i data-lucide="${t.isModified ? 'circle' : 'x'}" class="close-tab" 
                           style="${t.isModified ? 'fill: #f1fa8c;' : ''}"
                           onclick="event.stopPropagation(); tabManager.closeTab('${t.path}')"></i>
                    </div>
                `).join('');
                lucide.createIcons();
            }

            loadFile(path) {
                loadFile(path);
            }

            saveActive() {
                saveFile();
            }
        }

        class TreeManager {
            constructor(containerId) {
                this.container = document.getElementById(containerId);
                this.cache = {}; // path -> children
                this.rootData = null;
                let expanded = [];
                try {
                    if (window.localStorage) {
                        expanded = JSON.parse(localStorage.getItem('expandedFolders') || '[]');
                    }
                } catch (e) { console.warn("TreeManager: localStorage access failed", e); }
                this.expandedFolders = new Set(expanded);
            }
            async load() {
                console.log("TreeManager: Loading...");
                try {
                    const res = await fetch('/api/dashboard/tree');
                    if (!res.ok) throw new Error("Tree API returned " + res.status);
                    this.rootData = await res.json();
                    
                    // Initial load: fetch all expanded folders in parallel
                    const expandedPaths = [...this.expandedFolders];
                    await Promise.all(expandedPaths.map(path => this.fetchFolder(path)));
                    
                    this.render();
                } catch (e) {
                    console.error("TreeManager: Load failed", e);
                    this.container.innerHTML = `<div style="padding: 20px; color: #ff5555; font-size: 11px;">Failed to load tree: ${e.message}</div>`;
                } finally {
                    lucide.createIcons();
                }
            }
            async fetchFolder(path) {
                if (!path) return;
                try {
                    const res = await fetch(`/api/dashboard/tree?rel_path=${encodeURIComponent(path)}`);
                    const data = await res.json();
                    this.cache[path] = data.children;
                } catch (e) {
                    console.error("Failed to fetch folder", path, e);
                }
            }
            render() {
                if (!this.rootData) return;
                this.container.innerHTML = '';
                this.container.appendChild(this.renderItem(this.rootData, 0));
                lucide.createIcons();
            }

            renderItem(item, depth) {
                const div = document.createElement('div');
                div.className = 'tree-item';
                div.setAttribute('data-path', item.path);
                div.style.paddingLeft = (depth * 15) + 'px';
                
                const isFolder = item.type === 'folder';
                const isExpanded = this.expandedFolders.has(item.path);
                
                let iconName = 'file';
                if (isFolder) iconName = isExpanded ? 'chevron-down' : 'chevron-right';
                else if (item.name.endsWith('.md')) iconName = 'file-text';
                else if (item.name.endsWith('.yaml') || item.name.endsWith('.yml')) iconName = 'settings';
                else if (/\.(png|jpg|jpeg|gif|svg|webp)$/i.test(item.name)) iconName = 'image';

                div.innerHTML = `
                    <i data-lucide="${iconName}"></i>
                    <span>${item.name}</span>
                `;
                
                div.oncontextmenu = (e) => {
                    const items = [
                        { icon: 'edit-2', label: 'Rename', action: `window.treeManager.renameItem('${item.path}')` },
                        { icon: 'trash-2', label: 'Delete', action: `window.treeManager.deleteItem('${item.path}')` }
                    ];
                    if (isFolder) {
                        items.push({ icon: 'file-plus', label: 'New File', action: `window.treeManager.createItem('${item.path}', false)` });
                        items.push({ icon: 'folder-plus', label: 'New Folder', action: `window.treeManager.createItem('${item.path}', true)` });
                        items.push({ icon: 'upload', label: 'Upload Image', action: `window.treeManager.uploadToFolder('${item.path}')` });
                    } else if (/\.(png|jpg|jpeg|gif|svg|webp)$/i.test(item.name)) {
                        items.push({ icon: 'copy', label: 'Copy Figure Tag', action: `copyFigureTag('${item.path}')` });
                    }
                    window.contextMenu.show(e, items);
                };

                if (isFolder) {
                    div.onclick = (e) => { e.stopPropagation(); this.toggleFolder(item.path); };
                    const childrenContainer = document.createElement('div');
                    const wrapper = document.createElement('div');
                    wrapper.appendChild(div);
                    wrapper.appendChild(childrenContainer);

                    if (isExpanded) {
                        const children = item.path === "" ? item.children : this.cache[item.path];
                        if (children) {
                            children.forEach(child => {
                                childrenContainer.appendChild(this.renderItem(child, depth + 1));
                            });
                        } else {
                            const loading = document.createElement('div');
                            loading.className = 'tree-item';
                            loading.style.paddingLeft = ((depth + 1) * 15) + 'px';
                            loading.style.opacity = '0.5';
                            loading.innerHTML = '<i></i><span>Loading...</span>';
                            childrenContainer.appendChild(loading);
                        }
                    }
                    return wrapper;
                } else {
                    div.onclick = () => window.tabManager.openTab(item.path);
                    div.ondblclick = () => window.tabManager.openTab(item.path, false);
                    return div;
                }
            }
            async toggleFolder(path) {
                if (this.expandedFolders.has(path)) {
                    this.expandedFolders.delete(path);
                } else {
                    this.expandedFolders.add(path);
                    if (!this.cache[path]) {
                        this.render(); // Show loading state
                        await this.fetchFolder(path);
                    }
                }
                try {
                    if (window.localStorage) {
                        localStorage.setItem('expandedFolders', JSON.stringify([...this.expandedFolders]));
                    }
                } catch (e) {}
                this.render();
            }

            async renameItem(path) {
                const newName = prompt("Enter new name:", path.split('/').pop());
                if (!newName) return;
                const newPath = path.split('/').slice(0, -1).concat(newName).join('/');
                const res = await fetch('/api/dashboard/rename', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ old_path: path, new_path: newPath })
                });
                if (res.ok) this.load();
                else {
                    const data = await res.json();
                    alert("Rename failed: " + (data.detail || "Unknown error"));
                }
            }

            async deleteItem(path) {
                if (!confirm(`Move ${path} to trash?`)) return;
                const res = await fetch(`/api/dashboard/delete-item?path=${encodeURIComponent(path)}`, {
                    method: 'DELETE'
                });
                if (res.ok) {
                    if (activeFile === path) {
                        activeFile = null;
                        document.getElementById('active-filename').innerText = 'None';
                        editor.setValue('');
                    }
                    this.load();
                } else {
                    const data = await res.json();
                    alert("Delete failed: " + (data.detail || "Unknown error"));
                }
            }

            async createItem(parentPath, isFolder) {
                const name = prompt(`Enter new ${isFolder ? 'folder' : 'file'} name:`);
                if (!name) return;
                const res = await fetch('/api/dashboard/create-item', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ parent_path: parentPath, name, is_folder: isFolder })
                });
                if (res.ok) {
                    if (parentPath) this.expandedFolders.add(parentPath);
                    this.load();
                } else {
                    const data = await res.json();
                    alert("Creation failed: " + (data.detail || "Unknown error"));
                }
            }

            async uploadToFolder(path) {
                const input = document.getElementById('context-upload-input');
                input.onchange = async () => {
                    if (!input.files || input.files.length === 0) return;
                    const formData = new FormData();
                    formData.append('file', input.files[0]);
                    
                    document.getElementById('save-status').innerText = 'Uploading...';
                    const res = await fetch(`/api/dashboard/upload-item?target_path=${encodeURIComponent(path)}`, {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (res.ok) {
                        document.getElementById('save-status').innerText = 'Uploaded';
                        this.expandedFolders.add(path);
                        this.load();
                    } else {
                        const data = await res.json();
                        alert("Upload failed: " + data.detail);
                    }
                    input.value = '';
                };
                input.click();
            }
        }

        let editor;
        let activeFile = null;
        let saveTimeout;

        window.onload = () => {
            console.log("Glide IDE: Initializing...");
            try {
                let sidebarHidden = false;
                try {
                    if (window.localStorage) {
                        sidebarHidden = localStorage.getItem('sidebarHidden') === 'true';
                    }
                } catch (e) {}

                if (sidebarHidden) {
                    const sidebar = document.getElementById('sidebar');
                    const resizer = document.getElementById('resizer-left');
                    if (sidebar) sidebar.style.display = 'none';
                    if (resizer) resizer.style.display = 'none';
                }
                initResizers();
                
                editor = CodeMirror.fromTextArea(document.getElementById('editor'), {
                    mode: 'yaml-frontmatter',
                    theme: 'dracula',
                    lineNumbers: true,
                    lineWrapping: true,
                    extraKeys: {
                        "Enter": "newlineAndIndentContinueMarkdownList",
                        "Ctrl-B": (cm) => { toggleFormat(cm, '**'); },
                        "Ctrl-I": (cm) => { toggleFormat(cm, '*'); },
                        "Ctrl-L": (cm) => { toggleList(cm); },
                        "Ctrl-G": (cm) => { wrapTag(cm, 'span'); },
                        "Ctrl-1": (cm) => { setHeader(cm, 1); },
                        "Ctrl-2": (cm) => { setHeader(cm, 2); },
                        "Ctrl-3": (cm) => { setHeader(cm, 3); },
                        "Ctrl-S": (cm) => { saveFile(); return false; },
                        "Ctrl-Shift-B": (cm) => { buildPDF(); return false; }
                    }
                });

                // Global Shortcuts
                window.addEventListener('keydown', (e) => {
                    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
                        e.preventDefault();
                        saveFile();
                    }
                    if ((e.ctrlKey || e.metaKey) && e.key === 'r') {
                        e.preventDefault();
                        if (activeFile) loadFile(activeFile);
                    }
                    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'B') {
                        e.preventDefault();
                        buildPDF();
                    }
                    if ((e.ctrlKey || e.metaKey) && e.key === 'h') {
                        e.preventDefault();
                        openHelp();
                    }
                });

                window.contextMenu = new ContextMenu();
                window.tabManager = new TabManager();
                window.treeManager = new TreeManager('file-list');
                window.treeManager.load();

                runValidation();

                editor.on('change', () => {
                    if (activeFile) {
                        if (window.tabManager.activeTab && !window.tabManager.activeTab.isModified) {
                            window.tabManager.activeTab.isModified = true;
                            window.tabManager.renderTabs();
                        }
                        document.getElementById('save-status').innerText = 'Unsaved changes';
                    }
                });

                console.log("Glide IDE: Initialized successfully");
            } catch (e) {
                console.error("Glide IDE: Initialization error", e);
                alert("IDE failed to initialize: " + e.message);
            }
            lucide.createIcons();
        };

        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            const resizer = document.getElementById('resizer-left');
            const isHidden = sidebar.style.display === 'none';
            
            if (isHidden) {
                sidebar.style.display = 'flex';
                resizer.style.display = 'block';
                if (window.localStorage) localStorage.setItem('sidebarHidden', 'false');
            } else {
                sidebar.style.display = 'none';
                resizer.style.display = 'none';
                if (window.localStorage) localStorage.setItem('sidebarHidden', 'true');
            }
        }

        function initResizers() {
            const leftResizer = document.getElementById('resizer-left');
            const rightResizer = document.getElementById('resizer-right');
            const sidebar = document.getElementById('sidebar');
            const editorPane = document.getElementById('editor-pane');
            const overlay = document.getElementById('resize-overlay');

            let isDraggingLeft = false;
            let isDraggingRight = false;

            leftResizer.addEventListener('mousedown', (e) => { 
                isDraggingLeft = true; 
                overlay.style.display = 'block';
                leftResizer.classList.add('dragging'); 
                e.preventDefault();
            });
            
            rightResizer.addEventListener('mousedown', (e) => { 
                isDraggingRight = true; 
                overlay.style.display = 'block';
                rightResizer.classList.add('dragging'); 
                e.preventDefault();
            });

            document.addEventListener('mousemove', (e) => {
                if (isDraggingLeft) {
                    const newWidth = e.clientX;
                    if (newWidth > 150 && newWidth < 500) {
                        sidebar.style.width = newWidth + 'px';
                    }
                }
                if (isDraggingRight) {
                    const sidebarWidth = sidebar.offsetWidth;
                    const resizerWidth = 4;
                    const newEditorWidth = e.clientX - sidebarWidth - resizerWidth;
                    if (newEditorWidth > 200 && e.clientX < window.innerWidth - 300) {
                        editorPane.style.width = newEditorWidth + 'px';
                    }
                }
            });

            document.addEventListener('mouseup', () => {
                if (isDraggingLeft || isDraggingRight) {
                    isDraggingLeft = false;
                    isDraggingRight = false;
                    overlay.style.display = 'none';
                    leftResizer.classList.remove('dragging');
                    rightResizer.classList.remove('dragging');
                    if (editor) editor.refresh();
                }
            });
        }

        function toggleFormat(cm, symbol) {
            const selection = cm.getSelection();
            if (selection.length > 0) {
                cm.replaceSelection(symbol + selection + symbol);
            } else {
                const cursor = cm.getCursor();
                cm.replaceRange(symbol + symbol, cursor);
                cm.setCursor(cursor.line, cursor.ch + symbol.length);
            }
        }

        function toggleList(cm) {
            const selections = cm.listSelections();
            selections.forEach(sel => {
                for (let i = sel.from().line; i <= sel.to().line; i++) {
                    const line = cm.getLine(i);
                    if (line.startsWith('- ')) {
                        cm.replaceRange(line.substring(2), {line: i, ch: 0}, {line: i, ch: line.length});
                    } else {
                        cm.replaceRange('- ' + line, {line: i, ch: 0}, {line: i, ch: line.length});
                    }
                }
            });
        }

        function wrapTag(cm, tag) {
            const selection = cm.getSelection();
            const startTag = `<${tag}>`;
            const endTag = `</${tag}>`;
            if (selection.length > 0) {
                cm.replaceSelection(startTag + selection + endTag);
            } else {
                const cursor = cm.getCursor();
                const line = cm.getLine(cursor.line);
                cm.replaceRange(startTag + line + endTag, {line: cursor.line, ch: 0}, {line: cursor.line, ch: line.length});
            }
        }

        function setHeader(cm, level) {
            const cursor = cm.getCursor();
            const line = cm.getLine(cursor.line);
            const prefix = '#'.repeat(level) + ' ';
            const cleaned = line.replace(/^#+\s*/, '');
            cm.replaceRange(prefix + cleaned, {line: cursor.line, ch: 0}, {line: cursor.line, ch: line.length});
        }

        function copyFigureTag(path) {
            const tag = `::: figure\nsrc: ${path}\ncaption: Deskripsi Gambar\n:::`;
            navigator.clipboard.writeText(tag).then(() => {
                const status = document.getElementById('save-status');
                if (status) {
                    status.innerText = 'Copied Figure Tag!';
                    setTimeout(() => status.innerText = '', 2000);
                }
            }).catch(err => {
                alert('Failed to copy tag: ' + err);
            });
        }

        async function runValidation() {
            const indicator = document.getElementById('health-indicator');
            try {
                const res = await fetch('/api/validate');
                const data = await res.json();
                if (data.errors.length === 0) {
                    indicator.innerHTML = '🛡️ Project Health: <span style="color: #50fa7b">Perfect</span>';
                } else {
                    indicator.innerHTML = `🛡️ Project Health: <span style="color: #ff5555">${data.errors.length} Issues</span>`;
                }
            } catch (e) {
                indicator.innerHTML = '🛡️ Project Health: <span style="color: #ffb86c">Offline</span>';
            }
        }

        const BIB_TEMPLATES = {
            "Book": "id: book1\nauthor: Surname, N.\nyear: 2023\ntitle: Book Title\ntext: \"City: Publisher\"\n",
            "Web": "id: web1\nauthor: Author\nyear: 2023\ntitle: Page Title\ntext: \"URL or Reference\"\n",
            "Journal": "id: journal1\nauthor: Author\nyear: 2023\ntitle: Article Title\ntext: \"Journal Name, Vol(No), pp-pp\"\n"
        };

        function insertBibTemplate(type) {
            const template = BIB_TEMPLATES[type];
            if (!template) return;
            const cursor = editor.getCursor();
            editor.replaceRange("\n" + template + "\n", cursor);
            editor.focus();
        }

        async function loadFile(path) {
            activeFile = path;
            document.getElementById('active-filename').innerText = path;

            const isImage = /\.(png|jpg|jpeg|gif|svg|webp)$/i.test(path);
            const isBib = path.endsWith('bibliography.yaml') || path.endsWith('bib.yaml');

            document.getElementById('image-preview-pane').style.display = isImage ? 'flex' : 'none';
            document.querySelector('.CodeMirror').style.display = isImage ? 'none' : 'block';
            document.getElementById('bib-snippet-panel').style.display = isBib ? 'block' : 'none';

            // Highlighting active item in sidebar
            document.querySelectorAll('.tree-item').forEach(el => {
                el.classList.toggle('active', el.getAttribute('data-path') === path);
            });

            if (isImage) {
                // Use encodeURIComponent to handle spaces/special characters in path
                document.getElementById('image-preview').src = `/api/assets/${path}?t=${Date.now()}`;
                return;
            }

            try {
                const res = await fetch(`/api/file/${path}`);
                
                if (res.status === 404) {
                    alert(`File not found: ${path}. Closing tab.`);
                    window.tabManager.closeTab(path);
                    return;
                }

                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || 'Failed to load file');

                if (path.endsWith('.yaml') || path.endsWith('.yml')) {
                    editor.setOption('mode', 'yaml');
                } else {
                    editor.setOption('mode', 'yaml-frontmatter');
                }

                editor.setValue(data.content);
                editor.clearHistory();
            } catch (e) {
                alert("Error loading file: " + e.message);
            }
        }

        async function saveFile() {
            if (!activeFile) return;
            const isImage = /\.(png|jpg|jpeg|gif|svg|webp)$/i.test(activeFile);
            if (isImage) return;

            document.getElementById('save-status').innerText = 'Saving...';
            try {
                const res = await fetch(`/api/file/${activeFile}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ content: editor.getValue() })
                });

                if (res.ok) {
                    document.getElementById('save-status').innerText = 'Saved';
                    if (window.tabManager.activeTab) {
                        window.tabManager.activeTab.isModified = false;
                        window.tabManager.renderTabs();
                    }
                    refreshPreview();
                    runValidation();
                } else {
                    throw new Error('Save failed');
                }
            } catch (e) {
                document.getElementById('save-status').innerText = 'Save Error';
            }
        }

        async function buildPDF() {
            const overlay = document.getElementById('build-overlay');
            const progress = document.getElementById('build-progress');
            const btn = document.querySelector('button[title="Build PDF Document"]');
            const originalText = btn.innerHTML;

            try {
                let outputPath = null;

                // Check if running in pywebview to use native Save As dialog
                if (window.pywebview && window.pywebview.api && window.pywebview.api.save_as_dialog) {
                    const result = await window.pywebview.api.save_as_dialog();
                    if (!result) return;

                    if (Array.isArray(result) && result.length > 0) {
                        outputPath = String(result[0]);
                    } else {
                        outputPath = String(result);
                    }
                }

                // Show Overlay
                overlay.style.display = 'flex';
                btn.disabled = true;
                progress.innerText = 'Initializing WeasyPrint Engine...';

                setTimeout(() => { if (overlay.style.display === 'flex') progress.innerText = 'Processing Markdown & Layouts...'; }, 1000);
                setTimeout(() => { if (overlay.style.display === 'flex') progress.innerText = 'Generating PDF (this may take a while)...'; }, 2500);

                const res = await fetch('/api/build', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ output_path: outputPath })
                });
                const data = await res.json();

                if (res.ok) {
                    progress.innerText = 'Success! Document ready.';
                    setTimeout(() => { 
                        overlay.style.display = 'none';
                        alert('Success! PDF generated at:\n' + data.path);
                    }, 500);
                } else {
                    throw new Error(data.detail || 'Build failed');
                }
            } catch (e) {
                overlay.style.display = 'none';
                alert('Build Error: ' + e.message);
            } finally {
                btn.disabled = false;
                btn.innerHTML = originalText;
                lucide.createIcons();
            }
        }
        function refreshPreview() {
            document.getElementById('preview-iframe').contentWindow.location.reload();
        }

        async function openHelp() {
            try {
                const res = await fetch('/api/help');
                const data = await res.json();
                document.getElementById('help-content').innerHTML = data.html;
                document.getElementById('help-modal').style.display = 'block';
            } catch (e) {
                alert("Could not load help documentation.");
            }
        }

        async function openShortcuts() {
            try {
                const res = await fetch('/api/shortcuts');
                const data = await res.json();
                document.getElementById('help-content').innerHTML = data.html;
                document.getElementById('help-modal').style.display = 'block';
            } catch (e) {
                alert("Could not load shortcut reference.");
            }
        }

        async function openThemeRef() {
            try {
                const res = await fetch('/api/theme');
                const data = await res.json();
                document.getElementById('help-content').innerHTML = data.html;
                document.getElementById('help-modal').style.display = 'block';
            } catch (e) {
                alert("Could not load theme reference.");
            }
        }

        function closeHelp() {
            document.getElementById('help-modal').style.display = 'none';
        }

        window.onclick = function(event) {
            if (event.target == document.getElementById('help-modal')) {
                closeHelp();
            }
        }
    </script>
</body>
</html>
    """

def start_server(project_dir: Path):
    set_project_dir(project_dir)
    print(f"GLD Next IDE starting at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
