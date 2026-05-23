import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from gld_next.server import app
from gld_next.routes_dashboard import get_projects_dir

client = TestClient(app)

def test_get_file_tree(monkeypatch, tmp_path):
    # Setup a mock projects directory
    projects_dir = tmp_path / "projects"
    projects_dir.mkdir()
    
    # Create some files and folders
    (projects_dir / "project1").mkdir()
    (projects_dir / "project1" / "config.yaml").write_text("title: Project 1")
    (projects_dir / "project1" / "sections").mkdir()
    (projects_dir / "project1" / "sections" / "intro.md").write_text("# Intro")
    
    (projects_dir / "project2.gld").write_text("legacy project")
    
    # Mock get_projects_dir
    from gld_next import routes_dashboard
    monkeypatch.setattr(routes_dashboard, "get_projects_dir", lambda: projects_dir)
    
    response = client.get("/api/dashboard/tree")
    assert response.status_code == 200
    tree = response.json()
    
    assert tree["name"] == "projects"
    assert tree["type"] == "folder"
    
    children = {c["name"]: c for c in tree["children"]}
    assert "project1" in children
    assert "project2.gld" in children
    
    p1_children = {c["name"]: c for c in children["project1"]["children"]}
    assert "config.yaml" in p1_children
    assert "sections" in p1_children
    assert p1_children["config.yaml"]["path"] == "project1/config.yaml"

def test_get_file_by_path(monkeypatch, tmp_path):
    # Setup a mock projects directory
    projects_dir = tmp_path / "projects"
    projects_dir.mkdir()
    
    project_path = projects_dir / "my_project"
    project_path.mkdir()
    file_path = project_path / "note.txt"
    file_path.write_text("hello world")
    
    # Mock get_projects_dir in both routes_dashboard and routes_editor
    from gld_next import routes_dashboard, routes_editor
    monkeypatch.setattr(routes_dashboard, "get_projects_dir", lambda: projects_dir)
    monkeypatch.setattr(routes_editor, "get_projects_dir", lambda: projects_dir)
    
    # Test getting the file
    response = client.get("/api/file/my_project/note.txt")
    assert response.status_code == 200
    assert response.json()["content"] == "hello world"
    
    # Test non-existent file
    response = client.get("/api/file/non_existent.txt")
    assert response.status_code == 404
