---
name: glide-boost
description: Professional Markdown-to-PDF orchestration for GLIDE projects. Use to manage report structure, validate document health, and build formal PDFs via the GL-BOOST MCP server.
---

# GLIDE Boost

Orchestrate professional formal reports using the GLIDE framework.

## 🚀 Activation

The GLIDE tools are powered by an MCP server. Start it using:
```bash
python3 glide.py boost .
```

## 🛠️ Tools

Once the MCP server is active, use these tools:

- `glide_project_scout`: Map project chapters, assets, and config. Run for initial orientation.
- `glide_health_monitor`: Validate structural integrity, missing images, and heading levels.
- `glide_pdf_builder`: Build the professional 2-pass PDF with automatic page numbering.

## 📖 Standard Workflow

1.  **Scout**: Run `glide_project_scout` to understand the chapter sequence and metadata.
2.  **Monitor**: Run `glide_health_monitor` to detect errors in Markdown or missing assets.
3.  **Fix**: Address health issues (e.g., fix image paths, adjust heading levels).
4.  **Build**: Run `glide_pdf_builder` to generate the final `output.pdf`.

## ✍️ Writing Standards (Indonesian Formal Report)

- **Language**: Always write content in **Indonesian** using a semi-formal tutorial style.
- **Rules & Styling**: Follow the detailed Indonesian documentation in the `references/` folder:
    - [CONFIG.md](references/CONFIG.md): Global and frontmatter configuration.
    - [DESIGN.md](references/DESIGN.md): Visual layout and typography standards.
    - [TABLES.md](references/TABLES.md): Directive usage (figures, tables, fields).
- **Directives**:
    - Use `::: figure` for images to ensure they appear in the List of Figures.
    - Use `::: table` for formal tables.
    - Use `::: fields` for aligned Key : Value data (e.g., Student Identity).
- **Frontmatter**: Every `.md` must have `title`, `layout` (cover|front|main), and `page_pattern`.
