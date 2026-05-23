from pathlib import Path

PROJECT_DIR = Path(".")

def set_project_dir(new_dir: Path):
    global PROJECT_DIR
    PROJECT_DIR = Path(new_dir).resolve()
