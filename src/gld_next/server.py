from __future__ import annotations
import uvicorn
import os
import traceback
import yaml
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from starlette.exceptions import HTTPException as StarletteHTTPException
from .core import Project
from .renderer import PDFRenderer

app = FastAPI()
PROJECT_DIR: Path = Path(".")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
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
        <style>
            body { font-family: sans-serif; background: #191a21; color: #f8f8f2; padding: 40px; }
            .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; }
            .project-card { background: #282a36; padding: 20px; border-radius: 8px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }
            .project-actions { display: flex; gap: 10px; }
            button { background: #50fa7b; color: #282a36; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; font-weight: bold; }
            button:hover { background: #8be9fd; }
            button.secondary { background: #6272a4; color: #f8f8f2; }
            #import-input { display: none; }
        </style>
    </head>
    <body>
      <div class="header">
          <h1>Glide Projects</h1>
          <div>
              <input type="file" id="import-input" accept=".gld" onchange="importProject(this)">
              <button onclick="document.getElementById('import-input').click()">Import .gld</button>
          </div>
      </div>
      <div id="project-list">Loading...</div>
      <script>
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
                        <span>${p.type === 'folder' ? '📁' : '📄'} ${p.name}</span>
                        <div class="project-actions">
                            ${p.type === 'folder' ? `<button class="secondary" onclick="exportProject('${p.name}')">Export .gld</button>` : ''}
                            <button onclick="openProject('${p.name}')">Open</button>
                        </div>
                    </div>
                `).join('');
              });
        }

        loadProjects();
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
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GLD Next - IDE</title>
    <!-- CodeMirror -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/codemirror.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/theme/dracula.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/codemirror.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/mode/markdown/markdown.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/mode/yaml/yaml.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/mode/yaml-frontmatter/yaml-frontmatter.min.js"></script>
    
    <style>
        :root {
            --bg-color: #282a36;
            --sidebar-width: 280px;
            --toolbar-height: 50px;
            --accent-color: #6272a4;
            --text-color: #f8f8f2;
        }
        body, html { margin: 0; height: 100%; overflow: hidden; background: var(--bg-color); color: var(--text-color); font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        
        #app { display: flex; flex-direction: column; height: 100%; }
        
        #toolbar { height: var(--toolbar-height); background: #191a21; display: flex; align-items: center; padding: 0 20px; border-bottom: 1px solid #44475a; justify-content: space-between; flex-shrink: 0; }
        #main { display: flex; flex: 1; overflow: hidden; width: 100%; }
        
        /* Resizer Bars */
        .resizer {
            width: 4px;
            cursor: col-resize;
            background: #191a21;
            transition: background 0.2s;
            flex-shrink: 0;
            z-index: 10;
        }
        .resizer:hover, .resizer.dragging {
            background: #8be9fd;
        }

        #sidebar { width: var(--sidebar-width); background: #21222c; border-right: 1px solid #44475a; display: flex; flex-direction: column; flex-shrink: 0; }
        #sidebar .section-title { padding: 15px 15px 5px 15px; margin: 0; font-size: 11px; text-transform: uppercase; color: #6272a4; letter-spacing: 1px; }
        
        .scroll-area { flex: 1; overflow-y: auto; }
        .file-list { flex: 1; overflow-y: auto; }
        .file-item { padding: 8px 15px; cursor: pointer; border-left: 3px solid transparent; font-size: 13px; display: flex; align-items: center; }
        .file-item:hover { background: #44475a; }
        .file-item.active { background: #44475a; border-left-color: #8be9fd; }
        
        #editor-pane { width: 35%; display: flex; flex-direction: column; position: relative; flex-shrink: 0; }
        .CodeMirror { height: 100% !important; font-size: 14px; }
        
        #preview-pane { flex: 1; background: #525659; position: relative; overflow: hidden; min-width: 200px; }
        #preview-iframe { width: 100%; height: 100%; border: none; }
        
        .btn { background: #44475a; color: white; border: none; padding: 6px 12px; cursor: pointer; border-radius: 4px; font-size: 13px; margin-left: 8px; }
        .btn:hover { background: #6272a4; }
        .btn-primary { background: #50fa7b; color: #282a36; font-weight: bold; }
        
        .image-gallery { display: grid; grid-template-columns: 1fr 1fr; gap: 5px; padding: 10px; }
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
            <div style="display: flex; align-items: center;">
                <button class="btn" style="margin-right: 15px; background: #44475a;" onclick="window.location.href='/'">⬅ Back</button>
                <button class="btn" style="margin-right: 15px;" onclick="toggleSidebar()">☰</button>
                <div style="font-weight: bold; color: #ff79c6; cursor: pointer" onclick="location.reload()">GLD <span style="color: #f1fa8c;">NEXT</span></div>
            </div>
            <div>
                <span id="save-status" style="font-size: 12px; margin-right: 10px; color: #6272a4;"></span>
                <button class="btn" style="background: #bd93f9; color: #282a36; font-weight: bold;" onclick="openHelp()">❓ Help</button>
                <button class="btn" style="background: #ffb86c; color: #282a36; font-weight: bold;" onclick="openShortcuts()">⌨️ Shortcuts</button>
                <button class="btn" style="background: #8be9fd; color: #282a36; font-weight: bold;" onclick="openThemeRef()">🎨 Theme Guide</button>
                <button class="btn" onclick="createNewSection()">+ New Section</button>
                <button class="btn btn-primary" onclick="buildPDF()">Build PDF</button>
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
            const sidebarHidden = localStorage.getItem('sidebarHidden') === 'true';
            if (sidebarHidden) {
                document.getElementById('sidebar').style.display = 'none';
                document.getElementById('resizer-left').style.display = 'none';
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
        };

        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            const resizer = document.getElementById('resizer-left');
            const isHidden = sidebar.style.display === 'none';
            
            if (isHidden) {
                sidebar.style.display = 'flex';
                resizer.style.display = 'block';
                localStorage.setItem('sidebarHidden', 'false');
            } else {
                sidebar.style.display = 'none';
                resizer.style.display = 'none';
                localStorage.setItem('sidebarHidden', 'true');
            }
        }

        function initResizers() {
            const leftResizer = document.getElementById('resizer-left');
            const rightResizer = document.getElementById('resizer-right');
            const sidebar = document.getElementById('sidebar');
            const editorPane = document.getElementById('editor-pane');

            let isDraggingLeft = false;
            let isDraggingRight = false;

            leftResizer.addEventListener('mousedown', (e) => { isDraggingLeft = true; leftResizer.classList.add('dragging'); });
            rightResizer.addEventListener('mousedown', (e) => { isDraggingRight = true; rightResizer.classList.add('dragging'); });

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
                isDraggingLeft = false;
                isDraggingRight = false;
                leftResizer.classList.remove('dragging');
                rightResizer.classList.remove('dragging');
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
            try {
                const res = await fetch('/api/files');
                const data = await res.json();
                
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
                    selectFile(data.sections[0]);
                }
            } catch (e) {
                console.error("Failed to load files", e);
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
            const btn = event.target;
            const originalText = btn.innerText;
            btn.innerText = 'Building...';
            btn.disabled = true;
            
            try {
                const res = await fetch('/api/build', { method: 'POST' });
                const data = await res.json();
                
                if (res.ok) {
                    alert('PDF Generated: ' + data.path);
                } else {
                    throw new Error(data.detail || 'Build failed');
                }
            } catch (e) {
                alert('Build Error: ' + e.message);
            } finally {
                btn.innerText = originalText;
                btn.disabled = false;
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
    projects_dir = Path("projects")
    # Sanitize name to prevent path traversal
    safe_name = Path(name).name
    project_path = projects_dir / safe_name
    
    if not project_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")
        
    # Clean up previous temp projects before opening a new one
    cleanup_temp_dirs()
    
    if project_path.is_dir():
        # Folder-First: Use the directory directly
        init_app(project_path)
        return {"status": "ok", "redirect": "/editor"}
    elif project_path.suffix == ".gld":
        # Support legacy .gld files by unpacking to a temporary directory
        temp_dir = Path(tempfile.mkdtemp(prefix="glide_proj_"))
        OPEN_TEMP_DIRS.append(temp_dir)
        try:
            unpack_project(project_path, temp_dir)
            init_app(temp_dir)
            return {"status": "ok", "redirect": "/editor"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to unpack project: {str(e)}")
    else:
        raise HTTPException(status_code=400, detail="Unsupported project format")

@app.get("/api/dashboard/projects")
async def list_dashboard_projects():
    # List both .gld files and folders in 'projects/'
    projects_dir = Path("projects")
    projects_dir.mkdir(exist_ok=True)
    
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
        
    path.write_text(body.content, encoding="utf-8")
    return {"status": "ok"}

@app.post("/api/build")
async def build_api():
    renderer = PDFRenderer()
    output_name = "output.pdf"
    renderer.render_project(PROJECT_DIR, PROJECT_DIR / output_name)
    return {"status": "ok", "path": output_name}

@app.get("/preview", response_class=HTMLResponse)
async def preview():
    project = Project(PROJECT_DIR)
    env = get_template_env()
    return project.render_full_html(env, is_preview=True)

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

def init_app(project_dir: Path):
    global PROJECT_DIR
    PROJECT_DIR = project_dir.resolve()
    
    # Mount project-specific static files
    images_dir = PROJECT_DIR / "images"
    if images_dir.exists():
        app.mount("/images", StaticFiles(directory=str(images_dir)), name="images")
        
    app.mount("/assets", StaticFiles(directory=str(PROJECT_DIR)), name="assets")

def start_server(project_dir: Path):
    init_app(project_dir)
    print(f"GLD Next IDE starting at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
