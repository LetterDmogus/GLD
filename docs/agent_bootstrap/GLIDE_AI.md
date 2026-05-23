# GLIDE Project AI Assistant Guide

## Architecture
GLD Next (Generative Layout Document) project managed by GLIDE IDE. Markdown-based framework for professional PDF reports using WeasyPrint.

## File Map
- `sections/`: Chapter files (.md).
- `themes/`: Theme layouts and CSS.
- `config.yaml`: Global project settings.
- `bibliography.yaml`: Citation data.
- `images/`: Project assets.

## Markdown Syntax
- `::: figure`: Images with captions.
- `::: container`: Alignment classes (`left`, `center`, `right`, `justify`).
- `[@key]`: Citations.

## Config Reference
- `title`: Document title.
- `author`: Author name.
- `theme`: Theme name.
- `accent_color`: Hex color for accents.
- `margin_top`, `margin_bottom`, `margin_left`, `margin_right`: Page margins.
- `font_size`: Base font size.
- `font_family`: Base font family.

## Theming
- `layout.html`: Entry point.
- Standard CSS classes for styling.

## WeasyPrint
Paged Media engine. Supports `@page`, `page-break-before`, etc.
