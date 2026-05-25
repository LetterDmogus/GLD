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
    
    @property
    def layout(self) -> str:
        return self.metadata.get("layout", "default")

class Project:
    def __init__(self, project_dir: str | Path):
        self.project_dir = Path(project_dir).resolve()
        self.config = Config.load(self.project_dir)
        import mistune
        self.markdown = mistune.create_markdown(
            escape=False,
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

        # Figure Counter (State within this section processing)
        self._fig_count = 0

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
            
        md_files = sorted(list(sections_dir.glob("*.md")))
        cover_path = self.project_dir / "cover.md"
        if cover_path.exists():
            md_files.insert(0, cover_path)
            
        sections = []
        self.citations_used = []
        current_chapter = 0
        
        for p in md_files:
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
        sections = self.get_sections(is_preview=False) # This also fills citations_used
        
        # Check Images
        import re
        for s in sections:
            # Check Markdown style images: ![...](path)
            # and our new figure directive style (which rendered as <img src="...">)
            img_refs = re.findall(r'<img\s+.*?src=["\'](.*?)["\']', s.content_html)
            for ref in img_refs:
                # Handle absolute vs relative
                ref_path = self.project_dir / ref.lstrip('/')
                if not ref_path.exists():
                    errors.append({
                        "type": "error",
                        "file": s.path.name,
                        "message": f"Image not found: {ref}"
                    })
                    
        # Check Citations
        # The citations_used is already filled by get_sections calls
        # but we need to check the raw content for missing keys
        for s in sections:
            raw_content = s.path.read_text(encoding="utf-8")
            keys = re.findall(r'\[@(\w+)\]', raw_content)
            for k in keys:
                if k not in self.bib_data:
                    errors.append({
                        "type": "error",
                        "file": s.path.name,
                        "message": f"Citation key not found in bibliography: @{k}"
                    })
                    
        return errors

    def _generate_bibliography_html(self) -> str:
        if not self.citations_used:
            return ""
        
        html_out = '<div class="bibliography"><h1>Daftar Pustaka</h1><ul>'
        # Sort used citations by author
        sorted_keys = sorted(self.citations_used, key=lambda k: self.bib_data[k].get('author', '').lower())
        
        for key in sorted_keys:
            entry = self.bib_data[key]
            text = entry.get('text', f"{entry.get('author')}. ({entry.get('year')}). {entry.get('title')}.")
            html_out += f'<li>{text}</li>'
        html_out += '</ul></div>'
        return html_out

    def _generate_toc_html(self, data: List[Dict[str, Any]]) -> str:
        if not data: return ""
        html_out = '<div class="toc"><ul>'
        for item in data:
            html_out += f'<li class="toc-h{item["level"]}">'
            html_out += f'<a href="#{item["id"]}">'
            html_out += f'<span class="toc-text">{item["text"]}</span>'
            html_out += '<span class="toc-leader"></span>'
            html_out += f'<span class="page-num" href="#{item["id"]}"></span>'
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
            # Find all figures
            # <div class="figure-container" id="...">...<strong>Label</strong>: Caption</div>
            figures = re.findall(r'<div class="figure-container" id="(.*?)">.*?<strong>(.*?)</strong>:\s*(.*?)</div>', s.content_html, re.DOTALL)
            for fig_id, label, caption in figures:
                tof.append({
                    'id': fig_id,
                    'label': label,
                    'caption': caption.strip()
                })
        return tof

    def render_full_html(self, template_env, is_preview=False) -> str:
        import re
        import html
        sections = self.get_sections(is_preview=is_preview)
        toc_data = self._extract_toc_data(sections)
        tof_data = self._extract_tof_data(sections)
        bib_html = self._generate_bibliography_html()
        
        # TOC Attribute Parsing
        toc_html = ""
        toc_tag_found = False
        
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
                
                toc_html = self._generate_toc_html(filtered_toc)
                # Replace the tag in the content_html
                s.content_html = s.content_html.replace(match.group(0), toc_html)

        if not toc_tag_found:
            toc_html = self._generate_toc_html(toc_data)

        # In Theme Engine, layout.html is always the entry point for a theme
        template = template_env.get_template("layout.html")
        rendered_html = template.render(
            config=self.config,
            sections=sections,
            toc_data=toc_data,
            toc_html=toc_html,
            tof_data=tof_data,
            bibliography_html=bib_html,
            project_dir=self.project_dir.as_posix(),
            is_preview=is_preview
        )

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

        return rendered_html
