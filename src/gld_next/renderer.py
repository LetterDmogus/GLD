from __future__ import annotations
import os
import re
from io import BytesIO
from pathlib import Path
from typing import Dict, List, Optional, Any
from .core import Project

class PDFRenderer:
    def __init__(self, themes_dir: str | Path = "themes"):
        self.themes_dir = Path(themes_dir).resolve()

    def _parse_dim(self, dim: str) -> float:
        """Parse CSS dimensions (cm, mm, in, pt) to points."""
        match = re.match(r"([\d.]+)([a-z]+)", dim.lower())
        if not match:
            return 0.0
        val, unit = float(match.group(1)), match.group(2)
        if unit == "cm": return val * 28.3465
        if unit == "mm": return val * 2.83465
        if unit == "in": return val * 72.0
        if unit == "pt": return val
        return 0.0

    def render_project(self, project_dir: str | Path, output_path: str | Path):
        from weasyprint import HTML
        from jinja2 import Environment, FileSystemLoader
        from pypdf import PdfReader, PdfWriter
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        
        project = Project(project_dir)
        theme_path = self.themes_dir / project.config.theme
        if not theme_path.exists():
            theme_path = self.themes_dir / "default"
            
        env = Environment(loader=FileSystemLoader(str(theme_path)))
        
        # --- PASS 1: GHOST RENDER & PDF ANALYSIS ---
        # We need to know how many pages each section has.
        sections = project.get_sections()
        section_page_counts = []
        
        # Ghost render the HTML part (the whole document as if it were all HTML)
        # Note: We still do one full ghost render to get anchor positions for HTML parts.
        # But we must be careful: if a PDF is inserted between HTML sections, 
        # the anchor absolute positions in the final PDF will be shifted.
        
        ghost_html = project.render_full_html(env)
        ghost_doc = HTML(string=ghost_html, base_url=str(project_dir)).render()
        
        # Map anchors to their relative page in the ghost document
        ghost_anchors = {}
        for p_idx, page in enumerate(ghost_doc.pages):
            for anchor_name, pos in page.anchors.items():
                ghost_anchors[anchor_name] = p_idx + 1
        
        # Calculate actual page counts and absolute starts
        actual_sections_data = []
        total_abs_pages = 0
        
        # We need to correlate ghost pages back to sections.
        # Ghost render has section-start-X markers.
        ghost_section_starts = {}
        for i in range(1, len(sections) + 1):
            key = f"section-start-{i}"
            if key in ghost_anchors:
                ghost_section_starts[i] = ghost_anchors[key]

        # Build the final page sequence
        class PageSource:
            def __init__(self, section_idx, type="html", pdf_page=None, info=None):
                self.section_idx = section_idx
                self.type = type # "html" or "external_pdf"
                self.pdf_page = pdf_page # For external_pdf
                self.info = info # PageInfo dict

        final_pages = []
        counters = {"front": 0, "main": 0}
        
        # We render HTML pages one by one from the ghost doc and interleave with external PDFs
        html_page_idx = 0
        
        for i, section in enumerate(sections):
            s_num = i + 1
            if section.is_pdf:
                # Add all pages from this PDF
                reader = PdfReader(str(section.path))
                for p_idx in range(len(reader.pages)):
                    total_abs_pages += 1
                    # External PDFs don't usually get page numbers or resets, 
                    # but we track them as "main" if they are in sections
                    counters["main"] += 1
                    info = {
                        "abs": total_abs_pages,
                        "rel": counters["main"],
                        "style": "decimal",
                        "pattern": "none", # Don't stamp external PDFs by default
                        "is_first": (p_idx == 0)
                    }
                    final_pages.append(PageSource(i, "external_pdf", reader.pages[p_idx], info))
            else:
                # Find how many HTML pages belong to this section
                start_p = ghost_section_starts.get(s_num)
                if start_p is None: continue
                
                # End page is the start of next HTML section or end of doc
                end_p = len(ghost_doc.pages) + 1
                for next_s in range(s_num + 1, len(sections) + 1):
                    if next_s in ghost_section_starts:
                        end_p = ghost_section_starts[next_s]
                        break
                
                num_html_pages = end_p - start_p
                for _ in range(num_html_pages):
                    if html_page_idx >= len(ghost_doc.pages): break
                    total_abs_pages += 1
                    
                    layout = section.metadata.get("layout", "default")
                    group = "main"
                    if layout == "cover": group = "cover"
                    elif layout == "front": group = "front"
                    
                    style = project.config.page_number_style
                    if group == "front":
                        style = "lower-roman"
                        counters["front"] += 1
                        rel = counters["front"]
                    elif group == "main":
                        counters["main"] += 1
                        rel = counters["main"]
                    else:
                        rel = 0
                        
                    pattern = section.metadata.get("page_pattern", "")
                    if not pattern:
                        if layout == "cover": pattern = "none"
                        elif layout == "front": pattern = "center"
                        else: pattern = "formal"

                    info = {
                        "abs": total_abs_pages,
                        "rel": rel,
                        "style": style,
                        "layout": layout,
                        "group": group,
                        "pattern": pattern,
                        "is_first": (total_abs_pages == (final_pages[-1].info["abs"] + 1) if final_pages else True) if _ == 0 else False
                    }
                    # Note: is_first here is slightly tricky with mixed types. 
                    # Let's just use the loop index.
                    info["is_first"] = (_ == 0)

                    final_pages.append(PageSource(i, "html", html_page_idx, info))
                    html_page_idx += 1

        # Re-build ID to REL map for TOC (using the new absolute positions)
        id_to_rel_num = {}
        # We need to map anchor names to the rel number of the page they landed on
        # Anchors in ghost_doc are relative to HTML pages.
        for anchor_name, ghost_p in ghost_anchors.items():
            # Find which final_page corresponds to this ghost_p
            for p_source in final_pages:
                if p_source.type == "html" and p_source.pdf_page == (ghost_p - 1):
                    id_to_rel_num[anchor_name] = self._format_number(p_source.info["rel"], p_source.info["style"])
                    break

        # --- PASS 2: FINAL RENDER ---
        final_html = project.render_full_html(env, page_map=id_to_rel_num, clean_pagination=True)
        final_html_pdf_bytes = HTML(string=final_html, base_url=str(project_dir)).write_pdf()
        html_reader = PdfReader(BytesIO(final_html_pdf_bytes))
        
        # --- STAMPING & MERGING ---
        writer = PdfWriter()
        
        # Pre-parse margins
        m_top = self._parse_dim(project.config.margin_top)
        m_bottom = self._parse_dim(project.config.margin_bottom)
        m_right = self._parse_dim(project.config.margin_right)
        
        total_main_pages = counters["main"]

        for p_source in final_pages:
            if p_source.type == "external_pdf":
                page = p_source.pdf_page
            else:
                if p_source.pdf_page >= len(html_reader.pages): continue
                page = html_reader.pages[p_source.pdf_page]
            
            info = p_source.info
            
            # Apply Watermark if exists
            if project.config.watermark:
                watermark_packet = BytesIO()
                can = canvas.Canvas(watermark_packet, pagesize=A4)
                can.saveState()
                
                if project.config.watermark.startswith("logo:"):
                    logo_path = project_dir / project.config.watermark[5:]
                    if logo_path.exists():
                        can.setFillAlpha(0.1) # Transparent
                        can.drawImage(str(logo_path), A4[0]/4, A4[1]/4, width=A4[0]/2, preserveAspectRatio=True, mask='auto')
                else:
                    can.setFont("Helvetica-Bold", 60)
                    can.setFillAlpha(0.05)
                    can.translate(A4[0]/2, A4[1]/2)
                    can.rotate(45)
                    can.drawCentredString(0, 0, project.config.watermark)
                
                can.restoreState()
                can.save()
                watermark_packet.seek(0)
                wm_reader = PdfReader(watermark_packet)
                page.merge_page(wm_reader.pages[0])

            # Apply Page Numbers (only for non-cover/non-pdf/non-none)
            if info["pattern"] != "none" and info["rel"] > 0:
                num_str = self._format_number(info["rel"], info["style"])
                if project.config.show_total_pages and info["style"] == "decimal":
                    num_str = f"{num_str} / {total_main_pages}"
                
                stamp_packet = BytesIO()
                can = canvas.Canvas(stamp_packet, pagesize=A4)
                can.setFont("Times-Roman", 11)
                
                if info["pattern"] == "center":
                    can.drawCentredString(A4[0]/2, m_bottom / 2, num_str)
                elif info["pattern"] == "formal":
                    if info["is_first"]:
                        can.drawCentredString(A4[0]/2, m_bottom / 2, num_str)
                    else:
                        can.drawRightString(A4[0] - m_right, A4[1] - (m_top / 2), num_str)
                
                can.save()
                stamp_packet.seek(0)
                st_reader = PdfReader(stamp_packet)
                page.merge_page(st_reader.pages[0])
            
            writer.add_page(page)
            
        # Add Metadata
        writer.add_metadata({
            "/Title": project.config.title,
            "/Author": project.config.author,
            "/Subject": project.config.subject,
            "/Keywords": project.config.keywords,
            "/Producer": "GLIDE Engine (WeasyPrint + PyPDF)",
            "/Creator": "GLIDE IDE"
        })

        with open(output_path, "wb") as f:
            writer.write(f)
            
        return output_path

    def _format_number(self, n: int, style: str) -> str:
        if n <= 0: return ""
        if style == "lower-roman": return self._to_roman(n).lower()
        if style == "upper-roman": return self._to_roman(n).upper()
        return str(n)

    def _to_roman(self, n: int) -> str:
        val = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
        syb = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
        res = ''
        for i in range(len(val)):
            while n >= val[i]:
                res += syb[i]
                n -= val[i]
        return res
