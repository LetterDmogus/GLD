# Improved TOC System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking tracking.

**Goal:** Implement attributes for `[[TOC]]` (exclude/replace) and centralize TOC rendering in Python.

**Architecture:** 
- **Backend**: Update `Project.render_full_html` to parse attributes from `[[TOC]]` and generate filtered HTML.
- **Templates**: Simplify `layout.html` in themes to use the centralized `toc_html`.

**Tech Stack:** Python (Regex, Jinja2).

---

### Task 1: Centralized TOC Rendering & Attribute Parsing

**Files:**
- Modify: `src/gld_next/core.py`

- [ ] **Step 1: Implement `_generate_toc_html` helper**
Create a method that takes `toc_data` and returns the UL/LI string.

```python
    def _generate_toc_html(self, data: List[Dict[str, Any]]) -> str:
        if not data: return ""
        html = '<div class="toc"><ul>'
        for item in data:
            html += f'<li class="toc-h{item["level"]}">'
            html += f'<a href="#{item["id"]}">'
            html += f'<span class="toc-text">{item["text"]}</span>'
            html += '<span class="toc-leader"></span>'
            html += f'<span class="page-num" href="#{item["id"]}"></span>'
            html += '</a></li>'
        html += '</ul></div>'
        return html
```

- [ ] **Step 2: Implement TOC attribute parsing in `render_full_html`**
Use regex to find `[[TOC ...]]` in any section and apply filters.

```python
    def render_full_html(self, template_env, is_preview=False) -> str:
        sections = self.get_sections()
        toc_data = self._extract_toc_data(sections)
        
        # Find [[TOC ...]] in all sections
        import re
        toc_pattern = re.compile(r'\[\[TOC\s*(.*?)\s*\]\]')
        
        # We only process the FIRST TOC tag found in the entire document for simplicity, 
        # or iterate if multiple are needed.
        full_toc_html = ""
        for s in sections:
            match = toc_pattern.search(s.path.read_text(encoding="utf-8")) # Check raw content
            if match:
                attr_str = match.group(1)
                # Parse attributes: exclude="A, B" replace="C:D|E:F"
                # ... filtering logic ...
                # filtered_data = ...
                full_toc_html = self._generate_toc_html(filtered_data)
                break
        
        if not full_toc_html: # Fallback to default if no attributes
             full_toc_html = self._generate_toc_html(toc_data)
             
        # ... render template ...
```

- [ ] **Step 3: Commit Backend Logic**
```bash
git add src/gld_next/core.py
git commit -m "feat(core): implement centralized TOC rendering with attribute support"
```

### Task 2: Simplify Theme Templates

**Files:**
- Modify: `themes/default/layout.html`
- Modify: `themes/fresh-cake/layout.html`

- [ ] **Step 1: Remove manual TOC loop in `themes/default/layout.html`**
Replace the `{% set toc_html %}` block with just the variable usage.

- [ ] **Step 2: Same for `themes/fresh-cake/layout.html`**

- [ ] **Step 3: Commit Template Changes**
```bash
git add themes/default/layout.html themes/fresh-cake/layout.html
git commit -m "refactor(themes): use pre-rendered toc_html from backend"
```

### Task 3: Verification & Tests

**Files:**
- Create: `tests/test_toc_system.py`

- [ ] **Step 1: Write test for exclude/replace**
```python
def test_toc_filters():
    # Setup mock sections with specific headings
    # Test that [[TOC exclude="Intro"]] removes Intro
    # Test that [[TOC replace="A:B"]] renames A to B
```

- [ ] **Step 2: Run all tests**
```bash
PYTHONPATH=src .venv/bin/python3 -m pytest tests/
```
