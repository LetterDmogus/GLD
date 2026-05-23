import pytest
import shutil
from pathlib import Path
from fastapi.testclient import TestClient
from src.gld_next.server import app
from datetime import datetime
import src.gld_next.routes_dashboard as routes_dashboard

client = TestClient(app)

@pytest.mark.anyio
async def test_delete_project_to_trash_endpoint(tmp_path, monkeypatch):
    # Setup mock projects directory
    projects_dir = tmp_path / "projects"
    projects_dir.mkdir()
    
    # Mock get_projects_dir to return our temp projects dir
    monkeypatch.setattr(routes_dashboard, "get_projects_dir", lambda: projects_dir)
    
    # Create a dummy project
    project_name = "test_del_proj"
    project_path = projects_dir / project_name
    project_path.mkdir()
    (project_path / "config.yaml").write_text("title: Test")
    
    # Call the endpoint
    response = client.delete(f"/api/dashboard/delete/{project_name}")
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "Moved to trash" in data["message"]
    
    # Verify file system changes
    assert not project_path.exists()
    
    trash_dir = projects_dir / ".trash"
    assert trash_dir.exists()
    
    # Find the moved project in trash
    trashed_items = list(trash_dir.glob(f"{project_name}_*"))
    assert len(trashed_items) == 1
    assert trashed_items[0].is_dir()
    assert (trashed_items[0] / "config.yaml").exists()

@pytest.mark.anyio
async def test_delete_nonexistent_project(tmp_path, monkeypatch):
    projects_dir = tmp_path / "projects"
    projects_dir.mkdir()
    monkeypatch.setattr(routes_dashboard, "get_projects_dir", lambda: projects_dir)
    
    response = client.delete("/api/dashboard/delete/ghost_project")
    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"
