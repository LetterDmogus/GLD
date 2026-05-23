from __future__ import annotations
from pathlib import Path
from .core import Project

class PDFRenderer:
    def __init__(self, themes_dir: str | Path = "themes"):
        self.themes_dir = Path(themes_dir).resolve()
        
    def render_project(self, project_dir: str | Path, output_path: str | Path):
        from weasyprint import HTML
        from jinja2 import Environment, FileSystemLoader
        
        project = Project(project_dir)
        
        # Load theme-specific environment
        theme_path = self.themes_dir / project.config.theme
        if not theme_path.exists():
            # Fallback to default if selected theme doesn't exist
            theme_path = self.themes_dir / "default"
            
        env = Environment(loader=FileSystemLoader(str(theme_path)))
        html_content = project.render_full_html(env)
        
        # WeasyPrint needs base_url for relative assets like images
        HTML(string=html_content, base_url=str(project_dir)).write_pdf(str(output_path))
        return output_path
