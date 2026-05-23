# Glide IDE VS Code-like Refactor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform the Glide IDE into a modern, VS Code-like interface with a recursive file tree, tabbed editing, and unified file management.

**Architecture:** 
- **Backend**: Unified path-based APIs for file operations.
- **Frontend**: Vanilla JS state management for Tabs and Tree.
- **UI**: VS Code-inspired dark theme with custom context menus.

**Tech Stack:** Python (FastAPI), JavaScript (Vanilla, CodeMirror), CSS.

---

### Task 1: Backend API for Recursive Tree & Path Operations

**Files:**
- Modify: `src/gld_next/routes_dashboard.py`
- Modify: `src/gld_next/routes_editor.py`
- Test: `tests/test_tree_api.py`

- [ ] **Step 1: Implement `/api/tree` in `routes_dashboard.py`**
Create a function to recursively scan the directory.

```python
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
```

- [ ] **Step 2: Add Path-based File Operations**
Modify `routes_editor.py` to handle generic paths.

```python
@router.get("/api/file/{filepath:path}")
async def get_file_by_path(filepath: str):
    path = get_projects_dir() / filepath
    if not path.exists():
        raise HTTPException(status_code=404)
    return {"content": path.read_text(encoding="utf-8")}
```

- [ ] **Step 3: Commit Backend Changes**
```bash
git add src/gld_next/routes_dashboard.py src/gld_next/routes_editor.py
git commit -m "feat(api): add recursive tree and path-based file operations"
```

### Task 2: Frontend Skeleton & State Management

**Files:**
- Modify: `src/gld_next/server.py` (EDITOR_HTML section)

- [ ] **Step 1: Define `TabManager` and `TreeManager` classes**
Add skeletons to the `<script>` block.

```javascript
class TabManager {
    constructor() {
        this.tabs = []; // { path, isPreview, isModified }
        this.activeTab = null;
    }
    openTab(path, isPreview = true) { /* ... */ }
}

class TreeManager {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.expandedFolders = new Set(JSON.parse(localStorage.getItem('expandedFolders') || '[]'));
    }
    render(data) { /* ... */ }
}
```

- [ ] **Step 2: Commit Frontend Skeleton**
```bash
git add src/gld_next/server.py
git commit -m "refactor(ui): initialize TabManager and TreeManager skeletons"
```

### Task 3: File Tree Component Implementation

**Files:**
- Modify: `src/gld_next/server.py`

- [ ] **Step 1: Implement `TreeManager.render`**
Recursive rendering with chevron toggles.

```javascript
renderItem(item, depth = 0) {
    const div = document.createElement('div');
    div.className = 'tree-item';
    div.style.paddingLeft = (depth * 15) + 'px';
    // Add icon, name, and click listeners
    return div;
}
```

- [ ] **Step 2: Add CSS for Tree Items**
Add VS Code-like styles to the `<style>` block.

- [ ] **Step 3: Commit Tree Component**
```bash
git commit -m "feat(ui): implement recursive file tree with expand/collapse"
```

### Task 4: Tab System Implementation

**Files:**
- Modify: `src/gld_next/server.py`

- [ ] **Step 1: Implement Tab Switching Logic**
Handle single-click (preview) and double-click (permanent) behavior.

- [ ] **Step 2: Create Tab Bar UI**
Add a horizontal scrollable tab bar above the editor.

- [ ] **Step 3: Commit Tab System**
```bash
git commit -m "feat(ui): add VS Code style tab system with preview/permanent states"
```

### Task 5: Custom Context Menu & File Operations

**Files:**
- Modify: `src/gld_next/server.py`
- Modify: `src/gld_next/routes_dashboard.py`

- [ ] **Step 1: Create Custom Context Menu UI**
A floating `div` that appears on `contextmenu` event in the Tree.

- [ ] **Step 2: Connect Menu Actions to API**
Implement `renameFile`, `deleteFile`, and `uploadToFolder`.

- [ ] **Step 3: Commit Context Menu**
```bash
git commit -m "feat(ui): add custom context menu for file operations"
```

### Task 4: Unified Editor & Bibliography Snippets

**Files:**
- Modify: `src/gld_next/server.py`

- [ ] **Step 1: Implement Image Preview Mode**
Switch editor area to an `<img>` tag for binary files.

- [ ] **Step 2: Add Bibliography Snippet Panel**
A collapsible panel next to CodeMirror for inserting YAML templates.

- [ ] **Step 3: Commit Editor Enhancements**
```bash
git commit -m "feat(ui): add image previews and bibliography snippet panel"
```

### Task 7: Final Polish & Verification

- [ ] **Step 1: Update Keyboard Shortcuts**
Ensure `Ctrl+S` saves the active tab correctly.

- [ ] **Step 2: Verify all features**
Run full test suite.
```bash
.venv/bin/python3 -m pytest tests/
```
