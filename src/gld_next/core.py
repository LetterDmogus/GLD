from __future__ import annotations
import os
from pathlib import Path
import yaml
import frontmatter
import mistune
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

@dataclass
class Config:
    title: str = "Laporan Tugas"
    author: str = "Nama Penulis"
    theme: str = "default"
    accent_color: str = "#000000" # Default black for formal reports
    
    # Indonesian Formal Report Standards (4cm left, 3cm others)
    margin_top: str = "3cm"
    margin_bottom: str = "3cm"
    margin_left: str = "4cm"
    margin_right: str = "3cm"
    line_spacing: float = 1.5
    font_size: str = "12pt"
    font_family: str = "'Times New Roman', serif"
    page_number_style: str = "decimal"
    text_align: str = "justify" # Default alignment: justify, left, center, right
    heading_align: str = "center" # Default heading alignment
    paragraph_spacing: str = "1em" # Space after each paragraph
    heading_spacing: str = "1em" # Space after each heading
    first_line_indent: str = "0" # Indentation for the first line of paragraphs
    list_indent: str = "1cm" # Indentation for lists (space from margin to text)
    css: str = "" # Global custom CSS
    
    # PDF Enhancements
    show_total_pages: bool = False
    watermark: str = "" # Text or 'logo:path/to/img'
    subject: str = ""
    keywords: str = ""
    
    # Academic Features
    citation_style: str = "apa" # apa, ieee
    appendix_label: str = "Lampiran"
    
    @classmethod
    def load(cls, project_dir: Path) -> Config:
        cfg_path = project_dir / "config.yaml"
        if not cfg_path.exists():
            return cls()
        with open(cfg_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
            # Filter data to only include valid fields for Config dataclass
            valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
            filtered_data = {k: v for k, v in data.items() if k in valid_fields}
            return cls(**filtered_data)

@dataclass
class Section:
    path: Path
    metadata: Dict[str, Any]
    content_html: str
    chapter_num: Optional[int] = None
    is_pdf: bool = False
    
    @property
    def layout(self) -> str:
        return self.metadata.get("layout", "default")

class Project:
    def __init__(self, project_dir: str | Path):
        self.project_dir = Path(project_dir).resolve()
        self.config = Config.load(self.project_dir)
        import mistune
        from mistune.directives import Admonition
        
        # Syntax Highlighting with Pygments
        from pygments import highlight
        from pygments.lexers import get_lexer_by_name
        from pygments.formatters import html
        from pygments.util import ClassNotFound

        class HighlightRenderer(mistune.HTMLRenderer):
            def block_code(self, code, info=None):
                if info:
                    try:
                        lexer = get_lexer_by_name(info, stripall=True)
                        formatter = html.HtmlFormatter()
                        # We wrap it in our own div to allow the language label
                        highlighted = highlight(code, lexer, formatter)
                        return f'<div class="code-wrapper" data-lang="{info}">{highlighted}</div>'
                    except ClassNotFound:
                        pass
                return f'<div class="code-wrapper" data-lang="text"><pre><code>{mistune.escape(code)}</code></pre></div>'

        self.markdown = mistune.create_markdown(
            renderer=HighlightRenderer(escape=False),
            plugins=["strikethrough", "table", "url"]
        )
        self.bib_data = self._load_bibliography()
        self.citations_used = []
        
    def _load_bibliography(self) -> Dict[str, Any]:
        bib_path = self.project_dir / "bibliography.yaml"
        if not bib_path.exists():
            return {}
        with open(bib_path, "r", encoding="utf-8") as f:
            try:
                return yaml.safe_load(f) or {}
            except Exception:
                return {}

    def _process_directives(self, content: str, chapter_num: Optional[int] = None, is_preview: bool = False) -> str:
        import re
        
        # Custom List Item Handler (GLIDE-LI)
        # This bypasses Markdown's fickle indentation-based list logic.
        # It turns "1. Item" into a stable HTML block.
        def repl_custom_li(match):
            num = match.group(1)
            text = match.group(2)
            return f'<div class="glide-li"><span class="li-num">{num}.</span><div class="li-content">{text}</div></div>'

        # We apply this BEFORE other directives so they don't get mixed up
        content = re.sub(r'^(\d+)\.\s+(.*)$', repl_custom_li, content, flags=re.MULTILINE)

        # Counters (State within this section processing)
        self._fig_count = 0
        self._table_count = 0
        self._appendix_count = 0

        # Handle ::: figure
        def repl_figure(match):
            indent = match.group(1) or ""
            inner = match.group(2).strip()
            # Simple line-based parser for figure attributes
            data = {}
            for line in inner.split('\n'):
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        data[parts[0].strip().lower()] = parts[1].strip()
            
            src = data.get('src', '')
            caption = data.get('caption', '')
            
            # Smart path resolution for preview/IDE
            if not src.startswith(('http', 'https', '/')):
                # If we are in preview mode, ensure path points to /api/assets/
                if is_preview:
                    src = f"/api/assets/{src}"
            
            self._fig_count += 1
            label = f"Gambar {chapter_num}.{self._fig_count}" if chapter_num else f"Gambar {self._fig_count}"
            fig_id = f"fig-{chapter_num}-{self._fig_count}" if chapter_num else f"fig-{self._fig_count}"
            
            # NOTE: We do NOT prepend the indent to the HTML. 
            # If HTML is indented by 4 spaces, Markdown treats it as a code block.
            return f"""
<div class="figure-container" id="{fig_id}">
    <img src="{src}" alt="{caption}">
    <div class="figure-caption"><strong>{label}</strong>: {caption}</div>
</div>
"""

        # Updated regex to capture optional leading indentation
        content = re.sub(r'^([ \t]*)::: figure\s*\n(.*?)\n\1:::', repl_figure, content, flags=re.DOTALL | re.MULTILINE)

        # Handle ::: table
        def repl_table(match):
            indent = match.group(1) or ""
            inner = match.group(2).strip()
            
            caption = ""
            table_md = ""
            for line in inner.split('\n'):
                if line.lower().startswith('caption:'):
                    caption = line.split(':', 1)[1].strip()
                else:
                    table_md += line + "\n"
            
            self._table_count += 1
            label = f"Tabel {chapter_num}.{self._table_count}" if chapter_num else f"Tabel {self._table_count}"
            tab_id = f"tab-{chapter_num}-{self._table_count}" if chapter_num else f"tab-{self._table_count}"
            
            # Process table_md with mistune for HTML
            table_html = self.markdown(table_md.strip())
            
            return f"""
<div class="table-container" id="{tab_id}">
    <div class="table-caption"><strong>{label}</strong>: {caption}</div>
    {table_html}
</div>
"""

        content = re.sub(r'^([ \t]*)::: table\s*\n(.*?)\n\1:::', repl_table, content, flags=re.DOTALL | re.MULTILINE)

        # Handle ::: appendix
        def repl_appendix_dir(match):
            indent = match.group(1) or ""
            inner = match.group(2).strip()
            
            title = "Lampiran"
            content_md = ""
            for line in inner.split('\n'):
                if line.lower().startswith('title:'):
                    title = line.split(':', 1)[1].strip()
                else:
                    content_md += line + "\n"
            
            self._appendix_count += 1
            letter = chr(64 + self._appendix_count) # A, B, C...
            app_id = f"app-{letter}"
            label = f"{self.config.appendix_label} {letter}"
            
            html = self.markdown(content_md.strip())
            
            return f"""
<div class="appendix-container" id="{app_id}">
    <h2 class="appendix-title">{label}: {title}</h2>
    {html}
</div>
"""

        content = re.sub(r'^([ \t]*)::: appendix\s*\n(.*?)\n\1:::', repl_appendix_dir, content, flags=re.DOTALL | re.MULTILINE)

        # Handle ::: fields (Key : Value alignment)
        def repl_fields(match):
            indent = match.group(1) or ""
            inner = match.group(2).strip()
            rows = ""
            for line in inner.split('\n'):
                if ':' in line:
                    k, v = line.split(':', 1)
                    rows += f'<tr><td class="f-label">{k.strip()}</td><td class="f-sep">:</td><td class="f-value">{v.strip()}</td></tr>'
                else:
                    # Line without colon, span it across
                    rows += f'<tr><td colspan="3">{line.strip()}</td></tr>'
            return f'\n<table class="field-list">{rows}</table>\n'

        content = re.sub(r'^([ \t]*)::: fields\s*\n(.*?)\n\1:::', repl_fields, content, flags=re.DOTALL | re.MULTILINE)

        # Handle ::: container directives
        def repl_container(match):
            cls = match.group(1).strip()
            inner = match.group(2).strip()
            if cls in ['left', 'right', 'center', 'justify']:
                cls = f"text-{cls}"
            # Ensure there are blank lines around inner content for proper MD parsing
            return f'\n<div class="{cls}">\n\n{inner}\n\n</div>\n'

        content = re.sub(r':::\s*(\w+)\s*\n(.*?)\n:::', repl_container, content, flags=re.DOTALL)
        
        # Handle Citations [@key]
        def repl_citation(match):
            key = match.group(1)
            if key in self.bib_data:
                if key not in self.citations_used:
                    self.citations_used.append(key)
                
                style = self.config.citation_style.lower()
                if style == "ieee":
                    return f"[[CITE-{key}]]"
                
                # Default APA: (Author, Year)
                entry = self.bib_data[key]
                author = entry.get('author', 'Anon')
                year = entry.get('year', 'n.d.')
                return f'({author}, {year})'
            return f'<span style="color:red">[@{key} not found]</span>'
            
        content = re.sub(r'\[@(\w+)\]', repl_citation, content)
        
        return content

    def get_sections(self, is_preview: bool = False) -> List[Section]:
        import frontmatter
        sections_dir = self.project_dir / "sections"
        if not sections_dir.exists():
            sections_dir.mkdir(parents=True, exist_ok=True)
            
        # Support both .md and .pdf files
        all_files = sorted(list(sections_dir.glob("*")))
        valid_files = [f for f in all_files if f.suffix.lower() in [".md", ".pdf"]]
        
        cover_path = self.project_dir / "cover.md"
        if cover_path.exists():
            valid_files.insert(0, cover_path)
            
        sections = []
        self.citations_used = []
        current_chapter = 0
        
        for p in valid_files:
            if p.suffix.lower() == ".pdf":
                sections.append(Section(
                    path=p,
                    metadata={"layout": "main"}, # Default to main for PDFs in sections
                    content_html="", # No HTML for PDF
                    is_pdf=True
                ))
                continue

            post = frontmatter.load(p)
            layout = post.metadata.get("layout", "default")
            
            chapter_num = None
            if layout in ["default", "main"]:
                current_chapter += 1
                chapter_num = current_chapter
            
            processed_content = self._process_directives(post.content, chapter_num, is_preview)
            html_out = self.markdown(processed_content)
            
            # Auto-inject Heading IDs for TOC
            import re
            def add_id(match):
                level = match.group(1)
                text = match.group(2)
                slug = re.sub(r'[^\w]+', '-', text.lower()).strip('-')
                return f'<h{level} id="{slug}">{text}</h{level}>'
            
            html_out = re.sub(r'<h([1-6])>(.*?)</h\1>', add_id, html_out)
            
            sections.append(Section(
                path=p,
                metadata=post.metadata,
                content_html=html_out,
                chapter_num=chapter_num
            ))
            
        return sections

    def validate(self) -> List[Dict[str, str]]:
        errors = []
        try:
            sections = self.get_sections(is_preview=False)
        except Exception as e:
            return [{"type": "error", "location": "Project", "message": f"Failed to load sections: {str(e)}"}]
        
        import re
        for s in sections:
            # --- Check Images ---
            img_refs = re.findall(r'<img\s+[^>]*?src=["\'](.*?)["\']', s.content_html)
            for ref in img_refs:
                if ref.startswith(('http', 'https', 'data:')): continue
                ref_clean = ref.lstrip('/')
                if ref_clean.startswith('api/assets/'): ref_clean = ref_clean[len('api/assets/'):]
                
                ref_path = self.project_dir / ref_clean
                if not ref_path.exists():
                    errors.append({
                        "type": "error",
                        "location": str(s.path.relative_to(self.project_dir)),
                        "message": f"Image not found: {ref_clean}"
                    })
            
            # --- Check Heading Structure ---
            headings = re.findall(r'<h([1-6])', s.content_html)
            h_levels = [int(h) for h in headings]
            
            # 1. Multiple H1 Check
            h1_count = h_levels.count(1)
            layout = s.metadata.get('layout', 'default')
            if layout in ['main', 'default'] and h1_count > 2:
                errors.append({
                    "type": "warning",
                    "location": str(s.path.relative_to(self.project_dir)),
                    "message": f"Multiple Heading 1 detected ({h1_count}). Consider splitting into separate files if these are different chapters."
                })
            
            # 2. Skipped Levels Check (Hierarchy)
            last_level = 0
            for level in h_levels:
                if level > last_level + 1 and last_level != 0:
                    errors.append({
                        "type": "warning",
                        "location": str(s.path.relative_to(self.project_dir)),
                        "message": f"Skipped heading level detected: Heading {last_level} followed by Heading {level}."
                    })
                last_level = level
                    
        # --- Check Citations ---
        for s in sections:
            try:
                raw_content = s.path.read_text(encoding="utf-8")
                keys = re.findall(r'\[@(\w+)\]', raw_content)
                for k in keys:
                    if k not in self.bib_data:
                        errors.append({
                            "type": "error",
                            "location": str(s.path.relative_to(self.project_dir)),
                            "message": f"Citation key not found: @{k}"
                        })
            except Exception: pass
                    
        return errors

    def _generate_bibliography_html(self) -> str:
        if not self.citations_used:
            return ""
        
        # Sort used citations by author
        sorted_keys = sorted(list(set(self.citations_used)), key=lambda k: self.bib_data[k].get('author', '').lower())
        
        style = self.config.citation_style.lower()
        title = "Daftar Pustaka"
        
        html_out = f'<div class="bibliography"><h1>{title}</h1><ul>'
        for i, key in enumerate(sorted_keys):
            entry = self.bib_data[key]
            if style == "ieee":
                # [1] Author, "Title", Year.
                text = f"[{i+1}] {entry.get('author')}, \"{entry.get('title')}\", {entry.get('year')}."
            else:
                # Default APA: Author. (Year). Title.
                text = entry.get('text', f"{entry.get('author')}. ({entry.get('year')}). {entry.get('title')}.")
            
            html_out += f'<li id="cite-{key}">{text}</li>'
        html_out += '</ul></div>'
        return html_out

    def _generate_lot_html(self, data: List[Dict[str, Any]], page_map: Optional[Dict[str, int]] = None) -> str:
        if not data: return ""
        html_out = '<div class="toc"><ul>'
        for item in data:
            html_out += '<li class="toc-h2">'
            html_out += f'<a href="#{item["id"]}">'
            html_out += f'<span class="toc-text">{item["label"]}: {item["caption"]}</span>'
            html_out += '<span class="toc-leader"></span>'
            pnum = str(page_map.get(item['id'], "")) if page_map else ""
            html_out += f'<span class="page-num" href="#{item["id"]}">{pnum}</span>'
            html_out += '</a></li>'
        html_out += '</ul></div>'
        return html_out

    def _generate_loa_html(self, data: List[Dict[str, Any]], page_map: Optional[Dict[str, int]] = None) -> str:
        if not data: return ""
        html_out = '<div class="toc"><ul>'
        for item in data:
            html_out += '<li class="toc-h2">'
            html_out += f'<a href="#{item["id"]}">'
            html_out += f'<span class="toc-text">{item["label"]}: {item["title"]}</span>'
            html_out += '<span class="toc-leader"></span>'
            pnum = str(page_map.get(item['id'], "")) if page_map else ""
            html_out += f'<span class="page-num" href="#{item["id"]}">{pnum}</span>'
            html_out += '</a></li>'
        html_out += '</ul></div>'
        return html_out

    def _generate_toc_html(self, data: List[Dict[str, Any]], page_map: Optional[Dict[str, int]] = None) -> str:
        if not data: return ""
        html_out = '<div class="toc"><ul>'
        for item in data:
            html_out += f'<li class="toc-h{item["level"]}">'
            html_out += f'<a href="#{item["id"]}">'
            html_out += f'<span class="toc-text">{item["text"]}</span>'
            html_out += '<span class="toc-leader"></span>'
            
            pnum_attr = f' href="#{item["id"]}"'
            pnum_content = ""
            if page_map and item['id'] in page_map:
                pnum_content = str(page_map[item['id']])
            
            html_out += f'<span class="page-num"{pnum_attr}>{pnum_content}</span>'
            html_out += '</a></li>'
        html_out += '</ul></div>'
        return html_out

    def _generate_tof_html(self, data: List[Dict[str, Any]], page_map: Optional[Dict[str, int]] = None) -> str:
        if not data: return ""
        html_out = '<div class="toc"><ul>'
        for item in data:
            html_out += '<li class="toc-h2">'
            html_out += f'<a href="#{item["id"]}">'
            html_out += f'<span class="toc-text">{item["label"]}: {item["caption"]}</span>'
            html_out += '<span class="toc-leader"></span>'
            
            pnum_content = ""
            if page_map and item['id'] in page_map:
                pnum_content = str(page_map[item['id']])
                
            html_out += f'<span class="page-num" href="#{item["id"]}">{pnum_content}</span>'
            html_out += '</a></li>'
        html_out += '</ul></div>'
        return html_out

    def _extract_toc_data(self, sections: List[Section]) -> List[Dict[str, Any]]:
        import re
        toc = []
        for s in sections:
            # Find all headings with IDs
            headings = re.findall(r'<h([1-3]) id="(.*?)">(.*?)</h\1>', s.content_html)
            for level, slug, text in headings:
                # Strip HTML tags (like <span>) from the text for TOC display
                clean_text = re.sub(r'<[^>]+>', '', text)
                toc.append({
                    'level': int(level),
                    'id': slug,
                    'text': clean_text
                })
        return toc

    def _extract_tof_data(self, sections: List[Section]) -> List[Dict[str, Any]]:
        import re
        tof = []
        for s in sections:
            figures = re.findall(r'<div class="figure-container" id="(.*?)">.*?<strong>(.*?)</strong>:\s*(.*?)</div>', s.content_html, re.DOTALL)
            for fig_id, label, caption in figures:
                tof.append({'id': fig_id, 'label': label, 'caption': caption.strip()})
        return tof

    def _extract_lot_data(self, sections: List[Section]) -> List[Dict[str, Any]]:
        import re
        lot = []
        for s in sections:
            tables = re.findall(r'<div class="table-container" id="(.*?)">.*?<strong>(.*?)</strong>:\s*(.*?)</div>', s.content_html, re.DOTALL)
            for tab_id, label, caption in tables:
                lot.append({'id': tab_id, 'label': label, 'caption': caption.strip()})
        return lot

    def _extract_loa_data(self, sections: List[Section]) -> List[Dict[str, Any]]:
        import re
        loa = []
        for s in sections:
            apps = re.findall(r'<div class="appendix-container" id="(.*?)">.*?<h2 class="appendix-title">(.*?):\s*(.*?)</h2>', s.content_html, re.DOTALL)
            for app_id, label, title in apps:
                loa.append({'id': app_id, 'label': label, 'title': title.strip()})
        return loa

    def render_full_html(self, template_env, is_preview=False, page_map: Optional[Dict[str, int]] = None, clean_pagination: bool = False) -> str:
        import re
        import html
        sections = self.get_sections(is_preview=is_preview)
        toc_data = self._extract_toc_data(sections)
        tof_data = self._extract_tof_data(sections)
        lot_data = self._extract_lot_data(sections)
        loa_data = self._extract_loa_data(sections)
        bib_html = self._generate_bibliography_html()
        
        # TOC Attribute Parsing
        toc_html = ""
        toc_tag_found = False
        
        # Inject section start markers for page tracking
        for i, s in enumerate(sections):
            s.content_html = f'<div id="section-start-{i+1}"></div>' + s.content_html

        for s in sections:
            # Match [[TOC ...]] - handle potentially encoded quotes from mistune
            match = re.search(r'\[\[TOC\s*(.*?)\s*\]\]', s.content_html)
            if match:
                toc_tag_found = True
                attrs_raw = html.unescape(match.group(1))
                
                exclude = []
                replace = {}
                
                # exclude="Header1, Header2"
                exc_match = re.search(r'exclude="([^"]*)"', attrs_raw)
                if exc_match:
                    exclude = [x.strip().lower() for x in exc_match.group(1).split(',')]
                
                # replace="Old:New|A:B"
                rep_match = re.search(r'replace="([^"]*)"', attrs_raw)
                if rep_match:
                    pairs = rep_match.group(1).split('|')
                    for pair in pairs:
                        if ':' in pair:
                            k, v = pair.split(':', 1)
                            replace[k.strip().lower()] = v.strip()
                
                filtered_toc = []
                for item in toc_data:
                    item_text_lower = item['text'].lower()
                    if item_text_lower in exclude:
                        continue
                    
                    new_item = item.copy()
                    if item_text_lower in replace:
                        new_item['text'] = replace[item_text_lower]
                    
                    filtered_toc.append(new_item)
                
                toc_html = self._generate_toc_html(filtered_toc, page_map=page_map)
                # Replace the tag in the content_html
                s.content_html = s.content_html.replace(match.group(0), toc_html)

        if not toc_tag_found:
            toc_html = self._generate_toc_html(toc_data, page_map=page_map)

        # Build other list HTMLs
        tof_html = self._generate_tof_html(tof_data, page_map=page_map)
        lot_html = self._generate_lot_html(lot_data, page_map=page_map)
        loa_html = self._generate_loa_html(loa_data, page_map=page_map)

        # In Theme Engine, layout.html is always the entry point for a theme
        template = template_env.get_template("layout.html")
        rendered_html = template.render(
            config=self.config,
            sections=sections,
            toc_data=toc_data,
            toc_html=toc_html,
            tof_data=tof_data,
            tof_html=tof_html,
            lot_data=lot_data,
            lot_html=lot_html,
            loa_data=loa_data,
            loa_html=loa_html,
            bibliography_html=bib_html,
            project_dir=self.project_dir.as_posix(),
            is_preview=is_preview,
            clean_pagination=clean_pagination
        )

        # Global Tag Replacements
        rendered_html = rendered_html.replace("[[LOT]]", lot_html)
        rendered_html = rendered_html.replace("[[LOA]]", loa_html)
        rendered_html = rendered_html.replace("[[BIBLIOGRAPHY]]", bib_html)

        # Fix relative image paths for preview mode in standard Markdown images ![]()
        if is_preview:
            # Match <img src="relative/path"> but skip ones already pointing to /api/assets/ or absolute URLs
            def fix_img_src(match):
                full_tag = match.group(0)
                src = match.group(1)
                if src.startswith(('http', 'https', '/', 'data:')):
                    return full_tag
                return full_tag.replace(f'src="{src}"', f'src="/api/assets/{src}"')
            
            rendered_html = re.sub(r'<img\s+[^>]*?src=["\'](.*?)["\']', fix_img_src, rendered_html)

        # Handle IEEE citation placeholders in final render
        if self.config.citation_style.lower() == "ieee":
            sorted_keys = sorted(list(set(self.citations_used)), key=lambda k: self.bib_data[k].get('author', '').lower())
            for i, key in enumerate(sorted_keys):
                rendered_html = rendered_html.replace(f"[[CITE-{key}]]", f"[{i+1}]")

        return rendered_html
