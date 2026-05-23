import pytest
from pathlib import Path
from src.gld_next.core import Project

def test_generate_toc_html_basic():
    p = Project(".")
    data = [
        {'level': 1, 'id': 'h1', 'text': 'Header 1'},
        {'level': 2, 'id': 'h2', 'text': 'Header 2'}
    ]
    html = p._generate_toc_html(data)
    assert '<div class="toc"><ul>' in html
    assert '<li class="toc-h1"><a href="#h1"><span class="toc-text">Header 1</span>' in html
    assert '<li class="toc-h2"><a href="#h2"><span class="toc-text">Header 2</span>' in html
    assert '</ul></div>' in html

def test_generate_toc_html_empty():
    p = Project(".")
    assert p._generate_toc_html([]) == ""

def test_render_full_html_toc_parsing(tmp_path):
    # Setup dummy project
    project_dir = tmp_path / "proj"
    project_dir.mkdir()
    sections_dir = project_dir / "sections"
    sections_dir.mkdir()
    
    # Create a section with headers
    (sections_dir / "01.md").write_text("# Intro\n# Outro")
    
    # Create cover with [[TOC]]
    (project_dir / "cover.md").write_text('[[TOC exclude="Outro" replace="Intro:Introduction"]]')
    
    from src.gld_next.core import Project
    p = Project(project_dir)
    
    # Mock template_env and template
    class MockTemplate:
        def render(self, **kwargs):
            return kwargs
            
    class MockEnv:
        def get_template(self, name):
            return MockTemplate()
            
    env = MockEnv()
    result = p.render_full_html(env)
    
    # Debug
    for s in p.get_sections():
        print(f"DEBUG: {s.path.name} -> {s.content_html}")
    
    # Check if toc_html was generated and passed
    assert "toc_html" in result
    toc_html = result["toc_html"]
    assert "Introduction" in toc_html # New text
    assert "Outro" not in toc_html     # Excluded
    # We don't check for "Intro" because it might appear in href="#intro"
    assert ">Intro</span>" not in toc_html # But it shouldn't be the visible text
