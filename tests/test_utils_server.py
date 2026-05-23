from pathlib import Path
from src.gld_next.utils_server import PROJECT_DIR, set_project_dir

def test_set_project_dir():
    new_path = Path("/tmp/glide_test").resolve()
    set_project_dir(new_path)
    from src.gld_next import utils_server
    assert utils_server.PROJECT_DIR == new_path
