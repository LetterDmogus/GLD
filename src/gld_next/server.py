from __future__ import annotations
import uvicorn
import os
import traceback
import yaml
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from starlette.exceptions import HTTPException as StarletteHTTPException
from .core import Project
from .renderer import PDFRenderer
from .utils_server import PROJECT_DIR, set_project_dir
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

class FileContent(BaseModel):
    content: str

class BibEntry(BaseModel):
    id: str
    author: str
    year: str
    title: str
    text: str

def get_template_env(theme_name: str = "default"):
    theme_path = Path("themes") / theme_name
    if not theme_path.exists():
        theme_path = Path("themes") / "default"
    return Environment(loader=FileSystemLoader(str(theme_path)))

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
        </style>
    </head>
    <body>
      <div class="header">
          <h1>Glide Projects</h1>
          <div class="project-actions">
              <button onclick="createNewProject()"><i data-lucide="plus"></i> Create Project</button>
              <input type="file" id="import-input" accept=".gld" onchange="importProject(this)">
              <button class="secondary" onclick="document.getElementById('import-input').click()"><i data-lucide="upload"></i> Import .gld</button>
          </div>
      </div>
      <div id="project-list">Loading...</div>
      <script>
        function createNewProject() {
            const name = prompt("Enter new project name:");
            if (!name) return;
            
            fetch('/api/dashboard/create', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name })
            })
            .then(r => r.json())
            .then(data => {
                if (data.status === 'ok') loadProjects();
                else alert(data.detail || "Error creating project");
            });
        }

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

        function exportProject(name) {
            fetch('/api/dashboard/export/' + name, { method: 'POST' })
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
        .file-item { padding: 8px 15px; cursor: pointer; border-left: 3px solid transparent; font-size: 13px; display: flex; align-items: center; }
        .file-item.active { background: #44475a; border-left-color: #8be9fd; }
        
        #editor-pane { width: 35%; display: flex; flex-direction: column; position: relative; flex-shrink: 0; }
        .CodeMirror { height: 100% !important; font-size: 14px; }
        
        #preview-pane { flex: 1; background: #525659; position: relative; overflow: hidden; min-width: 200px; }
        #preview-iframe { width: 100%; height: 100%; border: none; }
        .image-thumb { width: 100%; aspect-ratio: 1; object-fit: cover; border-radius: 4px; cursor: pointer; border: 2px solid transparent; }
        .image-thumb:hover { border-color: #8be9fd; }
        
        .status-bar { height: 25px; background: #191a21; font-size: 11px; display: flex; align-items: center; padding: 0 10px; color: #6272a4; flex-shrink: 0; }
        
        input, textarea { outline: none; }

        /* Modal Styles */
        #help-modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.7); }
        .modal-content { background-color: #282a36; margin: 5% auto; padding: 20px; border: 1px solid #44475a; width: 80%; max-width: 900px; border-radius: 8px; max-height: 85vh; overflow-y: auto; position: relative; }
        .close { color: #6272a4; float: right; font-size: 28px; font-weight: bold; cursor: pointer; }
        .close:hover { color: #ff79c6; }
    </style>
</head>
<body>
    <div id="help-modal">
        <div class="modal-content">
            <span class="close" onclick="closeHelp()">&times;</span>
            <div id="help-content" class="help-body"></div>
        </div>
    </div>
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
                <div class="section-title">Project Settings</div>
                <div id="config-list"></div>
                <button class="btn" style="margin: 10px; width: calc(100% - 20px)" onclick="openBibManager()">📚 Manage Bibliography</button>
                
                <div class="section-title">Sections</div>
                <div class="file-list scroll-area" id="file-list"></div>
                
                <div class="section-title">Images</div>
                <div style="padding: 0 10px 10px 10px;">
                    <button class="btn" style="width: 100%; margin: 0;" onclick="document.getElementById('file-upload').click()">📤 Upload Image</button>
                    <input type="file" id="file-upload" style="display: none" onchange="uploadImage(this)">
                </div>
                <div class="scroll-area">
                    <div id="image-gallery" class="image-gallery"></div>
                </div>
            </div>

            <div class="resizer" id="resizer-left"></div>

            <div id="editor-pane">
                <div id="bib-form-container" style="display: none; padding: 20px; overflow-y: auto; height: 100%; background: #282a36;">
                    <h3>Add/Edit Citation</h3>
                    <div style="display: grid; gap: 10px;">
                        <input type="text" id="bib-id" placeholder="ID (e.g. buku1)" style="padding: 10px; background: #44475a; color: white; border: none; border-radius: 4px;">
                        <input type="text" id="bib-author" placeholder="Author (e.g. Sutejo, B.)" style="padding: 10px; background: #44475a; color: white; border: none; border-radius: 4px;">
                        <input type="text" id="bib-year" placeholder="Year (e.g. 2023)" style="padding: 10px; background: #44475a; color: white; border: none; border-radius: 4px;">
                        <input type="text" id="bib-title" placeholder="Title" style="padding: 10px; background: #44475a; color: white; border: none; border-radius: 4px;">
                        <textarea id="bib-text" placeholder="Full Reference Text (APA Style)" style="padding: 10px; background: #44475a; color: white; border: none; border-radius: 4px; height: 100px; resize: vertical;"></textarea>
                        <button class="btn btn-primary" style="padding: 10px;" onclick="addBibEntry()">Save Entry</button>
                    </div>
                    <hr style="margin: 30px 0; border: none; border-top: 1px solid #44475a;">
                    <div id="bib-list-items"></div>
                </div>
                <textarea id="editor"></textarea>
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
        let editor;
        let activeFile = null;
        let saveTimeout;

        window.onload = () => {
            const sidebarHidden = (window.localStorage && localStorage.getItem('sidebarHidden')) === 'true';
            if (sidebarHidden) {
                const sidebar = document.getElementById('sidebar');
                const resizer = document.getElementById('resizer-left');
                if (sidebar) sidebar.style.display = 'none';
                if (resizer) resizer.style.display = 'none';
            }
            initResizers();
            try {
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
            } catch (e) {
                console.error("Glide: CodeMirror failed to initialize", e);
                alert("Editor failed to load. Please refresh the page.");
            }

            // Global Shortcuts
            window.addEventListener('keydown', (e) => {
                if ((e.ctrlKey || e.metaKey) && e.key === 's') {
                    e.preventDefault();
                    saveFile();
                }
                if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'B') {
                    e.preventDefault();
                    buildPDF();
                }
                if ((e.ctrlKey || e.metaKey) && e.key === 'h') {
                    e.preventDefault();
                    openHelp();
                }
                if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'N') {
                    e.preventDefault();
                    createNewSection();
                }
            });

            loadFiles();
            loadImages();
            runValidation();

            editor.on('change', () => {
                if (activeFile && activeFile !== 'bibliography.yaml') {
                    clearTimeout(saveTimeout);
                    document.getElementById('save-status').innerText = 'Typing...';
                    saveTimeout = setTimeout(saveFile, 1000);
                }
            });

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

        async function loadFiles() {
            console.log("Glide: Starting loadFiles...");
            try {
                const res = await fetch('/api/files');
                if (!res.ok) {
                    console.error("Glide: /api/files returned error", res.status);
                    return;
                }
                const data = await res.json();
                console.log("Glide: File data received", data);
                
                const cfgList = document.getElementById('config-list');
                cfgList.innerHTML = data.configs.map(f => `
                    <div class="file-item ${f === activeFile ? 'active' : ''}" onclick="selectFile('${f}')">
                        ⚙️ ${f}
                    </div>
                `).join('');

                const list = document.getElementById('file-list');
                list.innerHTML = data.sections.map(f => `
                    <div class="file-item ${f === activeFile ? 'active' : ''}" onclick="selectFile('${f}')">
                        📄 ${f}
                    </div>
                `).join('');
                
                if (!activeFile && data.sections.length > 0) {
                    console.log("Glide: Auto-selecting first file", data.sections[0]);
                    selectFile(data.sections[0]);
                } else if (data.sections.length === 0) {
                    console.warn("Glide: Project has no sections.");
                }
            } catch (e) {
                console.error("Glide: loadFiles fetch error", e);
            }
        }

        async function loadImages() {
            try {
                const res = await fetch('/api/images');
                const images = await res.json();
                const gallery = document.getElementById('image-gallery');
                gallery.innerHTML = images.map(img => `
                    <div style="position: relative">
                        <img src="/images/${img}" class="image-thumb" title="${img}" 
                             onclick="copyFigureTag('${img}')">
                        <div style="font-size: 8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; text-align: center;">${img}</div>
                    </div>
                `).join('');
            } catch (e) {
                console.error("Failed to load images", e);
            }
        }

        function copyFigureTag(filename) {
            const tag = `::: figure\nsrc: images/${filename}\ncaption: Deskripsi Gambar\n:::`;
            navigator.clipboard.writeText(tag);
            document.getElementById('save-status').innerText = 'Copied Figure Block!';
            setTimeout(() => document.getElementById('save-status').innerText = '', 2000);
        }

        function copyToClipboard(text) {
            navigator.clipboard.writeText(text);
            document.getElementById('save-status').innerText = 'Copied Markdown Tag!';
            setTimeout(() => document.getElementById('save-status').innerText = '', 2000);
        }

        async function uploadImage(input) {
            if (!input.files || input.files.length === 0) return;
            
            const file = input.files[0];
            const formData = new FormData();
            formData.append('file', file);

            document.getElementById('save-status').innerText = 'Uploading...';
            try {
                const res = await fetch('/api/upload-image', {
                    method: 'POST',
                    body: formData
                });
                if (res.ok) {
                    document.getElementById('save-status').innerText = 'Uploaded';
                    loadImages();
                    runValidation();
                } else {
                    const data = await res.json();
                    alert("Upload failed: " + data.detail);
                }
            } catch (e) {
                alert("Upload error");
            }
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
                    console.warn("Validation Issues:", data.errors);
                }
            } catch (e) {
                indicator.innerHTML = '🛡️ Project Health: <span style="color: #ffb86c">Offline</span>';
            }
        }

        async function selectFile(filename) {
            activeFile = filename;
            document.getElementById('active-filename').innerText = filename;
            
            document.getElementById('bib-form-container').style.display = 'none';
            document.querySelector('.CodeMirror').style.display = 'block';

            try {
                const res = await fetch(`/api/file/${filename}`);
                const data = await res.json();
                
                if (!res.ok) throw new Error(data.detail || 'Failed to load file');

                if (filename.endsWith('.yaml') || filename.endsWith('.yml')) {
                    editor.setOption('mode', 'yaml');
                } else {
                    editor.setOption('mode', 'yaml-frontmatter');
                }
                
                editor.setValue(data.content);
                
                document.querySelectorAll('.file-item').forEach(el => {
                    el.classList.toggle('active', el.innerText.includes(filename));
                });
            } catch (e) {
                alert("Error loading file: " + e.message);
            }
        }

        async function openBibManager() {
            activeFile = "bibliography.yaml";
            document.getElementById('active-filename').innerText = "Bibliography Manager";
            document.getElementById('bib-form-container').style.display = 'block';
            document.querySelector('.CodeMirror').style.display = 'none';
            loadBibEntries();
        }

        async function loadBibEntries() {
            try {
                const bibDataRes = await fetch('/api/bib-data');
                const entries = await bibDataRes.json();
                
                const list = document.getElementById('bib-list-items');
                if (Object.keys(entries).length === 0) {
                    list.innerHTML = '<div style="color: #6272a4; text-align: center; margin-top: 20px;">No entries yet. Add your first citation above!</div>';
                    return;
                }
                
                list.innerHTML = Object.entries(entries).map(([id, val]) => `
                    <div style="background: #44475a; padding: 15px; margin-bottom: 10px; font-size: 13px; border-radius: 8px; border-left: 4px solid #50fa7b;">
                        <div style="display: flex; justify-content: space-between;">
                            <strong style="color: #ff79c6;">@${id}</strong>
                            <div>
                                <button class="btn" style="padding: 2px 10px;" onclick="copyToClipboard('[@${id}]')">Copy Tag</button>
                                <button class="btn" style="padding: 2px 10px; background: #6272a4;" onclick="editBibEntry('${id}')">Edit</button>
                            </div>
                        </div>
                        <div style="margin-top: 5px;">${val.author} (${val.year})</div>
                        <div style="color: #8be9fd; font-style: italic; margin-top: 5px;">${val.text}</div>
                    </div>
                `).join('');
            } catch (e) {
                console.error("Failed to load bib entries", e);
            }
        }

        async function addBibEntry() {
            const id = document.getElementById('bib-id').value;
            const entry = {
                author: document.getElementById('bib-author').value,
                year: document.getElementById('bib-year').value,
                title: document.getElementById('bib-title').value,
                text: document.getElementById('bib-text').value
            };
            
            if (!id) { alert("Please enter an ID"); return; }
            
            try {
                const res = await fetch('/api/bib-entry', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ id, ...entry })
                });
                
                if (!res.ok) {
                    const data = await res.json();
                    throw new Error(data.detail || "Failed to save entry");
                }
                
                document.getElementById('bib-id').value = '';
                document.getElementById('bib-author').value = '';
                document.getElementById('bib-year').value = '';
                document.getElementById('bib-title').value = '';
                document.getElementById('bib-text').value = '';
                
                loadBibEntries();
                refreshPreview();
                document.getElementById('save-status').innerText = 'Bibliography Updated';
            } catch (e) {
                alert("Error: " + e.message);
            }
        }

        async function editBibEntry(id) {
            const res = await fetch('/api/bib-data');
            const data = await res.json();
            const entry = data[id];
            
            document.getElementById('bib-id').value = id;
            document.getElementById('bib-author').value = entry.author;
            document.getElementById('bib-year').value = entry.year;
            document.getElementById('bib-title').value = entry.title;
            document.getElementById('bib-text').value = entry.text;
            
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }

        async function saveFile() {
            if (!activeFile || activeFile === 'bibliography.yaml') return;
            
            document.getElementById('save-status').innerText = 'Saving...';
            try {
                const res = await fetch(`/api/file/${activeFile}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ content: editor.getValue() })
                });
                
                const data = await res.json();
                
                if (res.ok) {
                    document.getElementById('save-status').innerText = 'Saved';
                    refreshPreview();
                    runValidation();
                } else {
                    throw new Error(data.detail || 'Unknown error');
                }
            } catch (e) {
                document.getElementById('save-status').innerText = 'Save Error';
                alert('Save Error: ' + e.message);
            }
        }

        async function createNewSection() {
            const name = prompt("Enter section filename (e.g. 02-analisis.md):");
            if (name) {
                try {
                    const res = await fetch(`/api/file/${name}`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ content: "---\ntitle: New Section\n---\n\n# New Section" })
                    });
                    if (!res.ok) {
                        const data = await res.json();
                        throw new Error(data.detail || "Failed to create section");
                    }
                    await loadFiles();
                    selectFile(name);
                } catch (e) {
                    alert("Error: " + e.message);
                }
            }
        }

        async function buildPDF() {
            const btn = document.querySelector('button[title="Build PDF Document"]');
            const originalText = btn.innerHTML;
            btn.innerHTML = '<span>Building...</span>';
            btn.disabled = true;
            
            try {
                let outputPath = null;
                
                // Check if running in pywebview to use native Save As dialog
                if (window.pywebview && window.pywebview.api && window.pywebview.api.save_as_dialog) {
                    console.log("Glide: Calling native save_as_dialog...");
                    const result = await window.pywebview.api.save_as_dialog();
                    console.log("Glide: Native dialog returned:", result, "Type:", typeof result);
                    
                    if (!result) {
                        console.log("Glide: User cancelled save dialog.");
                        btn.innerHTML = originalText;
                        btn.disabled = false;
                        lucide.createIcons();
                        return;
                    }
                    
                    // pywebview might return a tuple/list represented as an array in JS
                    if (Array.isArray(result) && result.length > 0) {
                        outputPath = String(result[0]);
                    } else {
                        outputPath = String(result);
                    }
                    console.log("Glide: Final resolved outputPath:", outputPath);
                }
                
                console.log("Glide: Sending build request with path:", outputPath);
                const res = await fetch('/api/build', { 
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ output_path: outputPath })
                });
                const data = await res.json();
                
                if (res.ok) {
                    alert('Success! PDF generated at:\n' + data.path);
                } else {
                    throw new Error(data.detail || 'Build failed');
                }
            } catch (e) {
                alert('Build Error: ' + e.message);
                console.error("Glide: Build failed:", e);
            } finally {
                btn.innerHTML = originalText;
                btn.disabled = false;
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

import tempfile
import shutil
from .package import unpack_project, pack_project

# Track temporary directories for cleanup to avoid leaks
OPEN_TEMP_DIRS: list[Path] = []

def cleanup_temp_dirs():
    """Remove all registered temporary project directories."""
    global OPEN_TEMP_DIRS
    for d in OPEN_TEMP_DIRS:
        if d.exists():
            try:
                shutil.rmtree(d)
            except Exception:
                pass
    OPEN_TEMP_DIRS.clear()

@app.on_event("shutdown")
async def shutdown_event():
    cleanup_temp_dirs()

@app.post("/api/dashboard/open/{name}")
async def open_project(name: str):
    base_dir = Path(__file__).parent.parent.parent.resolve()
    projects_dir = base_dir / "projects"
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

@app.get("/api/dashboard/projects")
async def list_dashboard_projects():
    # List both .gld files and folders in 'projects/'
    # Use absolute path to avoid ambiguity in desktop environments
    base_dir = Path(__file__).parent.parent.parent.resolve()
    projects_dir = base_dir / "projects"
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

@app.post("/api/dashboard/export/{name}")
async def export_project(name: str):
    projects_dir = Path("projects")
    # Sanitize name to prevent path traversal
    safe_name = Path(name).name
    project_path = projects_dir / safe_name

    if not project_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")

    if not project_path.is_dir():
        raise HTTPException(status_code=400, detail="Only folders can be exported to .gld")

    target_gld_path = projects_dir / f"{name}.gld"
    pack_project(project_path, target_gld_path)

    return {"status": "ok", "path": str(target_gld_path)}

@app.post("/api/dashboard/import")
async def import_project(file: UploadFile = File(...)):
    if not file.filename.endswith(".gld"):
        raise HTTPException(status_code=400, detail="Only .gld files are supported")

    projects_dir = Path("projects")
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

@app.post("/api/dashboard/create")
async def create_project(body: dict):
    name = body.get("name")
    if not name:
        raise HTTPException(status_code=400, detail="Project name is required")
    
    # Sanitize name
    safe_name = Path(name).name
    base_dir = Path(__file__).parent.parent.parent.resolve()
    projects_dir = base_dir / "projects"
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

@app.delete("/api/dashboard/delete/{name}")
async def delete_project(name: str):
    base_dir = Path(__file__).parent.parent.parent.resolve()
    projects_dir = base_dir / "projects"
    safe_name = Path(name).name
    target_path = projects_dir / safe_name
    
    if not target_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    
    try:
        if target_path.is_dir():
            shutil.rmtree(target_path)
        else:
            target_path.unlink()
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete project: {str(e)}")

@app.get("/api/files")
async def list_files():
    project = Project(PROJECT_DIR)
    sections_dir = PROJECT_DIR / "sections"
    
    configs = []
    if (PROJECT_DIR / "config.yaml").exists():
        configs.append("config.yaml")
        
    sections = []
    if (PROJECT_DIR / "cover.md").exists():
        sections.append("cover.md")
        
    if sections_dir.exists():
        sections.extend(sorted([f.name for f in sections_dir.glob("*.md")]))
        
    return {"configs": configs, "sections": sections}

@app.get("/api/images")
async def list_images():
    images_dir = PROJECT_DIR / "images"
    if not images_dir.exists():
        return []
    return sorted([f.name for f in images_dir.glob("*") if f.suffix.lower() in [".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"]])

@app.get("/api/bib-data")
async def get_bib_data():
    project = Project(PROJECT_DIR)
    return project.bib_data

@app.post("/api/bib-entry")
async def add_bib_entry(entry: BibEntry):
    bib_path = PROJECT_DIR / "bibliography.yaml"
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

@app.get("/api/file/{filename}")
async def get_file(filename: str):
    if filename == "config.yaml":
        path = PROJECT_DIR / "config.yaml"
    elif filename == "bibliography.yaml":
        path = PROJECT_DIR / "bibliography.yaml"
    elif filename == "cover.md":
        path = PROJECT_DIR / "cover.md"
    else:
        path = PROJECT_DIR / "sections" / filename
        
    if not path.exists():
        if filename == "bibliography.yaml":
            return {"content": ""}
        raise HTTPException(status_code=404, detail="File not found")
        
    return {"content": path.read_text(encoding="utf-8")}

@app.post("/api/file/{filename}")
async def save_file(filename: str, body: FileContent):
    if filename == "config.yaml":
        path = PROJECT_DIR / "config.yaml"
    elif filename == "bibliography.yaml":
        path = PROJECT_DIR / "bibliography.yaml"
    elif filename == "cover.md":
        path = PROJECT_DIR / "cover.md"
    else:
        path = PROJECT_DIR / "sections" / filename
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

class BuildRequest(BaseModel):
    output_path: Optional[str] = None

@app.post("/api/build")
async def build_api(request: Request):
    try:
        body = await request.json()
    except:
        body = {}
        
    print(f"Glide API: [BUILD] Request received. Body: {body}. Project: {PROJECT_DIR}")
    renderer = PDFRenderer()
    
    # Determine the target output path
    output_path_str = body.get("output_path")
    
    if output_path_str and output_path_str.strip():
        # User selected a path via Native Dialog
        output_path = Path(output_path_str).absolute()
        print(f"Glide API: [BUILD] Using user-selected path: {output_path}")
    else:
        # Default fallback to project folder
        output_path = (PROJECT_DIR / "output.pdf").absolute()
        print(f"Glide API: [BUILD] Falling back to default path: {output_path}")
        
    try:
        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Glide API: [BUILD] Starting WeasyPrint render to: {output_path}")
        renderer.render_project(PROJECT_DIR, output_path)
        
        if output_path.exists():
            print(f"Glide API: [BUILD] SUCCESS. File size: {output_path.stat().st_size} bytes")
            return {"status": "ok", "path": str(output_path)}
        else:
            raise Exception("File was not created after rendering")
            
    except Exception as e:
        print(f"Glide API: [BUILD] CRITICAL ERROR: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"PDF Build Failed: {str(e)}")

@app.get("/preview", response_class=HTMLResponse)
async def preview():
    try:
        # Use absolute path for PROJECT_DIR to avoid any resolution issues
        absolute_project_dir = PROJECT_DIR.resolve()
        project = Project(absolute_project_dir)
        env = get_template_env()
        return project.render_full_html(env, is_preview=True)
    except Exception as e:
        print(f"Glide API Error: Preview rendering failed: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/help")
async def get_help():
    doc_path = Path("docs/DOCUMENTATION.md")
    if not doc_path.exists():
        return {"html": "Documentation not found."}
    
    project = Project(PROJECT_DIR)
    html = project.markdown(doc_path.read_text(encoding="utf-8"))
    return {"html": html}

@app.get("/api/shortcuts")
async def get_shortcuts():
    doc_path = Path("docs/SHORTCUTS.md")
    if not doc_path.exists():
        return {"html": "Shortcut file not found."}
    
    project = Project(PROJECT_DIR)
    html = project.markdown(doc_path.read_text(encoding="utf-8"))
    return {"html": html}

@app.get("/api/theme")
async def get_theme():
    doc_path = Path("docs/THEMING.md")
    if not doc_path.exists():
        return {"html": "Theming guide not found."}
    
    project = Project(PROJECT_DIR)
    html = project.markdown(doc_path.read_text(encoding="utf-8"))
    return {"html": html}

@app.get("/api/validate")
async def validate_api():
    project = Project(PROJECT_DIR)
    errors = project.validate()
    return {"errors": errors}

@app.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    images_dir = PROJECT_DIR / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = images_dir / file.filename
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    return {"status": "ok", "filename": file.filename}

@app.get("/images/{filename:path}")
async def serve_image(filename: str):
    # Force search ONLY inside the project's images folder
    path = (PROJECT_DIR / "images" / filename).resolve()
    
    # Security: Ensure the resolved path is still inside the project dir
    if not str(path).startswith(str(PROJECT_DIR.resolve())):
        print(f"Glide API: Security Block - Attempted to access outside project: {path}")
        raise HTTPException(status_code=403)
        
    print(f"Glide API: Serving image from {path}")
    if not path.exists():
        print(f"Glide API: Image NOT FOUND at {path}")
        raise HTTPException(status_code=404)
    return FileResponse(str(path))

@app.get("/assets/{path:path}")
async def serve_asset(path: str):
    full_path = (PROJECT_DIR / path).resolve()
    print(f"Glide API: Serving asset {path} from {full_path}")
    if not full_path.exists():
        print(f"Glide API: Asset NOT FOUND at {full_path}")
        raise HTTPException(status_code=404)
    return FileResponse(str(full_path))

def start_server(project_dir: Path):
    set_project_dir(project_dir)
    print(f"GLD Next IDE starting at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
