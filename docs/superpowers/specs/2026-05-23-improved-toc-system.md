# Design Spec: Improved TOC System

Enhancing the `[[TOC]]` placeholder with attributes for filtering and renaming headers.

## 1. Background & Motivation
Currently, `[[TOC]]` is a static placeholder that includes all headers. Users need the ability to exclude specific pages (like "Daftar Isi" itself) or rename headers in the TOC without changing the actual document headings.

## 2. Syntax Definition
The new syntax supports optional attributes within the double brackets:
`[[TOC exclude="Header 1, Header 2" replace="Old Title:New Title|Another:Revised"]]`

### Attributes:
- **`exclude`**: Comma-separated list of header texts to remove from the TOC.
- **`replace`**: Pipe-separated list of `Old:New` pairs to rename items in the TOC.
- **Matching**: Case-insensitive, global match across all header levels.

## 3. Architecture & Logic

### 3.1 Backend Processing (`src/gld_next/core.py`)
- **Parsing**: Use regex `\[\[TOC\s*(.*?)\s*\]\]` to capture the attribute string.
- **Attribute Extraction**: Parse the captured string into a list for `exclude` and a dictionary for `replace`.
- **Filtering Loop**:
    1. Iterate through `toc_data`.
    2. Skip items matching the `exclude` list.
    3. Update `text` for items matching keys in the `replace` dictionary.
- **HTML Generation**: Centralize TOC HTML generation in Python to ensure consistency across themes.

### 3.2 Template Simplification
- Themes will no longer manually loop through `toc_data` for the main TOC.
- Python will provide a pre-rendered `toc_html` variable.
- Templates will simply perform a string replacement of the tag with the generated HTML.

## 4. User Experience
- Default behavior: `[[TOC]]` works exactly as before.
- Advanced usage: Users can clean up their TOC directly from the Markdown file.

## 5. Verification Plan
- **Automated**: Test cases for tags with various attribute combinations (only exclude, only replace, both, none).
- **Manual**: Verify that "Daftar Isi" is hidden from the TOC when specified, and that renamed items link correctly to their original IDs.
