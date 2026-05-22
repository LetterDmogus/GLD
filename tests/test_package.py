import os
from pathlib import Path
from src.gld_next.package import pack_project, unpack_project

def test_pack_and_unpack_project(tmp_path):
    # Setup dummy project folder
    project_dir = tmp_path / "my_project"
    project_dir.mkdir()
    (project_dir / "config.yaml").write_text("title: Test")
    
    # Target .gld file and unpack destination
    gld_file = tmp_path / "my_project.gld"
    unpack_dir = tmp_path / "unpacked_project"
    
    # Action: Pack
    pack_project(project_dir, gld_file)
    assert gld_file.exists()
    
    # Action: Unpack
    unpack_project(gld_file, unpack_dir)
    assert (unpack_dir / "config.yaml").exists()
    assert (unpack_dir / "config.yaml").read_text() == "title: Test"
