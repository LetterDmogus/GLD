# Agent Helper & Project Boost Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the "Agent Boost" feature to provide AI agents with immediate project context via a master template file.

**Architecture:** 
- **Template**: A markdown file containing comprehensive project rules.
- **Backend**: Update `create_project` API to optionally copy the template.
- **Frontend**: Replace simple prompt with a custom modal for project creation.

**Tech Stack:** Python (FastAPI), JavaScript, HTML/CSS.

---

### Task 1: Create Master AI Template

**Files:**
- Create: `docs/agent_bootstrap/GLIDE_AI.md`

- [ ] **Step 1: Write the `GLIDE_AI.md` content**
Include sections for Architecture, File Map, Markdown Syntax, Config Reference, and Theming.

- [ ] **Step 2: Commit Template**
```bash
git add docs/agent_bootstrap/GLIDE_AI.md
git commit -m "feat: add master AI helper template"
```

### Task 2: Backend Logic for Boost Flag

**Files:**
- Modify: `src/gld_next/routes_dashboard.py`

- [ ] **Step 1: Update `create_project` endpoint**
Accept `agent_boost` boolean in the request body and implement the file copy logic.

```python
@router.post("/create")
async def create_project(body: dict):
    name = body.get("name")
    agent_boost = body.get("agent_boost", False)
    # ... standard creation logic ...
    
    if agent_boost:
        template_path = Path(__file__).parent.parent.parent / "docs" / "agent_bootstrap" / "GLIDE_AI.md"
        if template_path.exists():
            shutil.copy(template_path, target_dir / "GLIDE_AI.md")
```

- [ ] **Step 2: Commit Backend Changes**
```bash
git add src/gld_next/routes_dashboard.py
git commit -m "feat(api): handle agent_boost flag in project creation"
```

### Task 3: Upgrade Dashboard UI to Modal

**Files:**
- Modify: `src/gld_next/server.py` (DASHBOARD_HTML section)

- [ ] **Step 1: Add Create Project Modal HTML/CSS**
Add a hidden modal `div` with a text input for name and a checkbox for Agent Boost.

- [ ] **Step 2: Implement Modal JS Logic**
Replace `createNewProject` function to show/hide the modal and collect data from the form.

- [ ] **Step 3: Commit UI Changes**
```bash
git add src/gld_next/server.py
git commit -m "feat(ui): replace project prompt with a proper creation modal"
```

### Task 4: Verification

- [ ] **Step 1: Verify manual creation**
Run the GUI, create a project with "Agent Boost" checked, and verify `GLIDE_AI.md` exists in the new project.

- [ ] **Step 2: Final Polish**
Ensure the modal styling matches the Dracula theme.
