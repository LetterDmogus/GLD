# Design Spec: Agent Helper & Project Boost

Providing AI Agents with immediate project context and rules to enhance productivity in GLIDE projects.

## 1. Background & Motivation
AI agents often require initial instruction to understand specific project architectures and styling rules. The "Agent Boost" feature automates this by providing a comprehensive `GLIDE_AI.md` file in new projects, acting as a "Source of Truth" for AI assistants.

## 2. Component: Knowledge Base Template
A master template will be created at `docs/agent_bootstrap/GLIDE_AI.md`.

### Content Sections:
- **Architecture**: Explanation of GLD Next and GLIDE IDE.
- **File Map**: Role of `sections/`, `themes/`, `config.yaml`, and `bibliography.yaml`.
- **Markdown Syntax**: Detailed guide for `::: figure`, `::: container`, and `[@citation]` keys.
- **Configuration Reference**: All valid fields in `config.yaml` and their impact.
- **Theming Guide**: How to modify `layout.html` and standard CSS classes.
- **PDF Engine Constraints**: Tips for WeasyPrint (Paged Media CSS).

## 3. Component: Dashboard Integration
- **UI**: A checkbox added to the "Create New Project" prompt.
- **Label**: "Enable Agent Boost (Recommended for AI assistance)".

## 4. Backend Logic
- **Endpoint**: `POST /api/dashboard/create` updated to accept `agent_boost: boolean`.
- **Action**: If true, copy the template file to the root of the newly created project directory.

## 5. User Experience
- When a user opens a boosted project in an AI-powered environment, the agent scans the root directory, finds `GLIDE_AI.md`, and immediately knows how to help with layout, components, and theming.

## 6. Verification Plan
- **Automated**: Verify project creation with/without the boost flag.
- **Manual**: Create a project with the boost enabled and verify `GLIDE_AI.md` exists and contains the correct template content.
