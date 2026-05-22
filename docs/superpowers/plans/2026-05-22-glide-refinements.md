# Glide Final Refinement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement UI refinements (Sidebar Toggle, Back button, Modal scroll fix) and pivot the project handling to "Folder-First" (editing directly in `projects/`).

**Architecture:** Update the FastAPI backend and Frontend HTML/CSS/JS within `src/gld_next/server.py`. Ensure the Dashboard opens projects directly from their folders.

**Tech Stack:** FastAPI, Jinja2/HTML/CSS, JavaScript (CodeMirror integration).

---

## Task 1: UI Polish (CSS & Layout)

**Files:**
- Modify: `src/gld_next/server.py`

- [ ] **Step 1: Fix Modal Scroll CSS**
Update the CSS in `editor_index()` inside `server.py`. Set `.modal-content` to have `max-height: 85vh;` and `overflow-y: auto;`.

- [ ] **Step 2: Add Sidebar Toggle Logic (CSS/JS)**
Add a toggle button (☰) and logic to hide/show the sidebar. Save the state in `localStorage`.

- [ ] **Step 3: Add Back Button to Editor**
Add a "⬅ Back" button in the editor toolbar that redirects to `/`.

- [ ] **Step 4: Commit**
```bash
git add src/gld_next/server.py
git commit -m "feat: add sidebar toggle, back button, and fix modal scrolling"
```

---

## Task 2: Folder-First API Refinement

**Files:**
- Modify: `src/gld_next/server.py`

- [ ] **Step 1: Simplify `open_project` to use direct folder access**
Remove any logic that extracts to temporary folders for normal project opening. Point `init_app` directly to the path in `projects/`.

- [ ] **Step 2: Commit**
```bash
git add src/gld_next/server.py
git commit -m "refactor: use folder-first project management"
```

---

## Task 3: Export/Import .gld Feature

**Files:**
- Modify: `src/gld_next/server.py`
- Modify: `src/gld_next/package.py`

- [ ] **Step 1: Add Export API**
Implement `/api/projects/export/{name}` that calls `pack_project` to create a `.gld` file for download or sharing.

- [ ] **Step 2: Add Import UI & API**
Add functionality to the Dashboard to upload a `.gld` file and unpack it into a new folder in `projects/`.

- [ ] **Step 3: Commit**
```bash
git add src/gld_next/server.py src/gld_next/package.py
git commit -m "feat: add export and import for .gld packages"
```
