import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from gld_next.server import app
from gld_next import utils_server

client = TestClient(app)

def test_lazy_tree_logic(tmp_path):
    # Setup mock project
    project_dir = tmp_path / "my_project"
    project_dir.mkdir()
    (project_dir / "root_file.txt").touch()
    sections_dir = project_dir / "sections"
    sections_dir.mkdir()
    (sections_dir / "section1.md").touch()
    
    # Set the active project
    utils_server.set_project_dir(project_dir)
    
    # Test Root level request
    response = client.get("/api/dashboard/tree")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "my_project"
    assert data["type"] == "folder"
    
    # Should only have immediate children
    child_names = [c["name"] for c in data["children"]]
    assert "root_file.txt" in child_names
    assert "sections" in child_names
    
    # Verify non-recursive (no "children" in children nodes)
    sections_node = next(c for c in data["children"] if c["name"] == "sections")
    assert "children" not in sections_node
    
    # Test Subdir request
    response = client.get("/api/dashboard/tree?rel_path=sections")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "sections"
    assert len(data["children"]) == 1
    assert data["children"][0]["name"] == "section1.md"

def test_file_read_path(tmp_path):
    project_dir = tmp_path / "my_project"
    project_dir.mkdir()
    file_path = project_dir / "note.txt"
    file_path.write_text("hello world")
    
    utils_server.set_project_dir(project_dir)
    
    # Test getting the file using relative path
    response = client.get("/api/file/note.txt")
    assert response.status_code == 200
    assert response.json()["content"] == "hello world"
