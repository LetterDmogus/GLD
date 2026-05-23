from pathlib import Path
import shutil

PROJECT_DIR = Path(".")

# Track temporary directories for cleanup to avoid leaks
OPEN_TEMP_DIRS: list[Path] = []

def set_project_dir(new_dir: Path):
    global PROJECT_DIR
    PROJECT_DIR = Path(new_dir).resolve()

def cleanup_temp_dirs():
    """Remove all registered temporary project directories."""
    global OPEN_TEMP_DIRS
    for d in OPEN_TEMP_DIRS:
        if d.exists():
            try:
                shutil.rmtree(d)
            except Exception:
                pass
    OPEN_TEMP_DIRS.clear()
