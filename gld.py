#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
import os

# Add src to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from gld_next.renderer import PDFRenderer
from gld_next.core import Project

def cmd_init(project_dir: Path, agent_boost: bool = True):
    project_dir.mkdir(parents=True, exist_ok=True)
    (project_dir / "sections").mkdir(exist_ok=True)
    (project_dir / "images").mkdir(exist_ok=True)
    
    # Create sample config with all available options documented
    with open(project_dir / "config.yaml", "w") as f:
        f.write("# GLD Next Configuration\n")
        f.write("title: \"Laporan Baru\"\n")
        f.write("author: \"Nama Anda\"\n")
        f.write("\n# Tampilan (Theming)\n")
        f.write("accent_color: \"#000000\"  # Warna judul & aksen (Hex)\n")
        f.write("font_family: \"'Times New Roman', serif\" # Font utama\n")
        f.write("font_size: \"12pt\"       # Ukuran font konten\n")
        f.write("\n# Tata Letak (Layout - Standar Indonesia: 4-4-3-3)\n")
        f.write("margin_top: \"3cm\"\n")
        f.write("margin_bottom: \"3cm\"\n")
        f.write("margin_left: \"4cm\"\n")
        f.write("margin_right: \"3cm\"\n")
        f.write("line_spacing: 1.5        # Spasi antar baris\n")
        f.write("paragraph_spacing: \"1em\" # Jarak antar paragraf\n")
        f.write("heading_spacing: \"1em\"   # Jarak setelah judul\n")
        f.write("first_line_indent: \"0\"   # Indentasi baris pertama (misal: 1cm atau 1.5em)\n")
        f.write("list_indent: \"1cm\"        # Jarak indentasi untuk list (ul/ol)\n")
        f.write("text_align: \"justify\"     # Perataan teks: justify, left, center, right\n")
        f.write("\n# Custom CSS Global\n")
        f.write("css: |\n")
        f.write("  /* Tulis CSS kustom Anda di sini */\n")
        f.write("  /* b { color: var(--accent-color); } */\n")
        f.write("\n# Penomoran Halaman\n")
        f.write("page_number_style: \"decimal\" # decimal, lower-roman, upper-roman\n")
        f.write("show_total_pages: false      # Tampilkan 'Halaman X / Y'\n")
        
        f.write("\n# PDF Enhancements (Professional)\n")
        f.write("subject: \"\"                 # Subjek dokumen (Metadata)\n")
        f.write("keywords: \"\"                # Kata kunci (Metadata)\n")
        f.write("watermark: \"\"               # Teks watermark atau 'logo:images/logo.png'\n")
        
    # Create sample cover
    with open(project_dir / "cover.md", "w") as f:
        f.write("---\nlayout: cover\n---\n\n# LAPORAN TUGAS\n\n![Logo](images/logo.png)\n\n### Disusun Oleh: Nama\n")
        
    # Create sample section
    with open(project_dir / "sections" / "01-pendahuluan.md", "w") as f:
        f.write("---\ntitle: \"Pendahuluan\"\n---\n\n# BAB 1: Pendahuluan\n\nIni adalah isi pendahuluan.")

    # --- AGENT SKILLS & BOOTSTRAP ---
    glide_engine_path = Path(__file__).resolve()
    # --- AGENT SKILLS & BOOTSTRAP ---
    glide_engine_path = Path(__file__).resolve()
    glide_root = glide_engine_path.parent
    skill_template_dir = glide_root / "docs" / "skills" / "glide-boost"

    # Smart Venv Detection
    glide_venv_python = glide_root / ".venv" / "bin" / "python"
    if not glide_venv_python.exists():
        glide_venv_python = Path(sys.executable).resolve()

    if agent_boost:
        import shutil
        # Create .agents/skills/glide-boost structure
        target_skill_dir = project_dir / ".agents" / "skills" / "glide-boost"
        if skill_template_dir.exists():
            target_skill_dir.mkdir(parents=True, exist_ok=True)
            shutil.copytree(skill_template_dir, target_skill_dir, dirs_exist_ok=True)

    # Create a tiny proxy script 'glide.py' for easy access by agents
    with open(project_dir / "glide.py", "w") as f:

        f.write("import os, sys, subprocess\n")
        f.write(f"GLIDE_PYTHON = r'{glide_venv_python}'\n")
        f.write(f"GLIDE_ENGINE = r'{glide_engine_path}'\n")
        f.write("if __name__ == '__main__':\n")
        f.write("    # Forward all arguments to the engine using the correct venv python\n")
        f.write("    cmd = [GLIDE_PYTHON, GLIDE_ENGINE] + sys.argv[1:]\n")
        f.write("    subprocess.run(cmd)\n")

    print(f"Project initialized at {project_dir}")

def cmd_build(project_dir: Path):
    project = Project(project_dir)
    print("Validating project...")
    errors = project.validate()
    
    if errors:
        print("\n❌ Validation Failed:")
        for err in errors:
            print(f"  - [{err['file']}] {err['message']}")
        print("\nPlease fix these issues before building.\n")
        return 1

    output_path = project_dir / "output.pdf"
    renderer = PDFRenderer()
    renderer.render_project(project_dir, output_path)
    print(f"✅ PDF generated: {output_path}")
    return 0

def cmd_dev(project_dir: Path):
    from gld_next.server import start_server
    start_server(project_dir)

def cmd_boost(project_dir: Path):
    from gld_next.boost import start_boost
    start_boost(project_dir)

def main():
    parser = argparse.ArgumentParser(description="GLD Next - Markdown to PDF Framework")
    sub = parser.add_subparsers(dest="command", required=True)
    
    p_init = sub.add_parser("init", help="Initialize a new project")
    p_init.add_argument("project_dir", type=Path)
    p_init.add_argument("--no-agent-boost", action="store_false", dest="agent_boost", default=True, help="Disable Agent Boost (Skills) during initialization")
    
    p_build = sub.add_parser("build", help="Build PDF from project")
    p_build.add_argument("project_dir", type=Path)
    
    p_dev = sub.add_parser("dev", help="Start live preview server")
    p_dev.add_argument("project_dir", type=Path)

    p_boost = sub.add_parser("boost", help="Start GL-BOOST MCP server for AI Agents")
    p_boost.add_argument("project_dir", type=Path)
    
    args = parser.parse_args()
    
    # Intelligent Path Resolution
    project_dir = args.project_dir
    if args.command != "init" and not project_dir.exists():
        # Try looking inside projects/ folder
        alt_path = Path("projects") / project_dir
        if alt_path.exists():
            project_dir = alt_path
        else:
            print(f"❌ Error: Project directory '{project_dir}' not found.")
            return 1
    
    if args.command == "init":
        cmd_init(args.project_dir, agent_boost=args.agent_boost)
    elif args.command == "build":
        raise SystemExit(cmd_build(project_dir))
    elif args.command == "dev":
        cmd_dev(project_dir)
    elif args.command == "boost":
        cmd_boost(project_dir)

if __name__ == "__main__":
    main()
