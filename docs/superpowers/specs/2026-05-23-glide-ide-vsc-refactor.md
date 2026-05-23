# Design Spec: Glide IDE VS Code-like Refactor

Modernizing the Glide IDE with a tree-based explorer, tabbed editing, and unified file management.

## 1. Background & Motivation
The current IDE has separate sections for "Sections", "Project Settings", and "Images". This is limiting and doesn't follow standard developer workflows. Users want a more flexible, VS Code-like experience with a unified file explorer and tabbed editing.

## 2. Architecture & Data Flow

### 2.1 Backend Changes
- **Recursive Tree API**: New `GET /api/tree` to scan the entire `PROJECT_DIR` and return a recursive JSON structure.
- **Unified File API**: 
    - `GET /api/file/{path:path}`: Retrieve any file's content.
    - `POST /api/file/{path:path}`: Save any file's content (with atomic write).
- **File Operations**:
    - `POST /api/file/rename`: Rename file or folder.
    - `DELETE /api/file/delete`: Move to `.trash/` with timestamp.
    - `POST /api/file/create`: Create new file/folder.
    - `POST /api/file/upload`: Upload image/file to a specific target directory.

### 2.2 Frontend State Management
- **Tree State**: Track expanded/collapsed folders in `localStorage`.
- **Tab State**: Array of objects: `[{ path, isPreview, isModified, type }]`.
- **Active Tab**: Currently focused file.

## 3. UI Components

### 3.1 Sidebar (The Explorer)
- **File Tree**:
    - Recursive list of all files/folders (including `.venv`, `.git`, etc.).
    - Expand/Collapse folders with chevron icons.
    - Different icons for `.md`, `.yaml`, images, and folders.
- **Custom Context Menu**:
    - Right-click on tree item to show: *New File, New Folder, Rename, Delete, Upload Here*.
    - Styling: VS Code dark theme with icons.

### 3.2 Tab System
- **Tab Bar**: Horizontal bar above the editor.
- **VS Code Logic**:
    - *Single Click*: Open in "Preview" tab (italic title, replaced by next single click).
    - *Double Click / Edit*: Make tab "Permanent".
- **Dirty Indicator**: Dot icon for unsaved changes.

### 3.3 Unified Editor
- **Content Switching**:
    - **Markdown/YAML**: Show CodeMirror editor.
    - **Images**: Show high-res preview with checkered background.
    - **Bibliography**: Open `bibliography.yaml` in CodeMirror + show a "Citations Snippets" panel on the right for quick template insertion.

## 4. User Experience Details
- **Delete Behavior**: Moving a file/folder to `.trash/` triggers a UI refresh and removes the tab if open.
- **Rename Behavior**: Updating a path updates the active tab's reference and the tree.
- **Image Upload**: Uploading to a folder automatically expands that folder and selects the new file.

## 5. Verification Plan
- **Backend Tests**: Verify recursive tree generation and path-based file operations.
- **UI Tests**: 
    - Verify clicking a file opens it in a tab.
    - Verify right-click menu actions (Rename/Delete).
    - Verify image preview loads correctly.
    - Verify system folders (.venv) are visible and browsable.
