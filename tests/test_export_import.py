import os
import shutil
import io
import zipfile
from pathlib import Path
from fastapi.testclient import TestClient
from src.gld_next.server import app

client = TestClient(app)

def test_export_project(tmp_path):
    # Setup a folder project in 'projects/'
    projects_dir = Path("projects")
    projects_dir.mkdir(exist_ok=True)
    
    test_proj = "test_export_proj"
    test_path = projects_dir / test_proj
    test_path.mkdir(exist_ok=True)
    (test_path / "config.yaml").write_text("title: Test Export")
    
    try:
        response = client.post(f"/api/dashboard/export/{test_proj}")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        
        gld_file = projects_dir / f"{test_proj}.gld"
        assert gld_file.exists()
        
        # Verify it's a valid zip
        with zipfile.ZipFile(gld_file, 'r') as zip_ref:
            assert "config.yaml" in zip_ref.namelist()
            
    finally:
        # Cleanup
        if test_path.exists():
            shutil.rmtree(test_path)
        if (projects_dir / f"{test_proj}.gld").exists():
            (projects_dir / f"{test_proj}.gld").unlink()

def test_export_project_custom_path(tmp_path):
    # Setup a folder project in 'projects/'
    projects_dir = Path("projects")
    projects_dir.mkdir(exist_ok=True)
    
    test_proj = "test_export_custom"
    test_path = projects_dir / test_proj
    test_path.mkdir(exist_ok=True)
    (test_path / "config.yaml").write_text("title: Test Custom Export")
    
    custom_target = tmp_path / "custom_location.gld"
    
    try:
        response = client.post(
            f"/api/dashboard/export/{test_proj}",
            json={"target_path": str(custom_target)}
        )
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert response.json()["path"] == str(custom_target)
        
        assert custom_target.exists()
        
        # Verify it's a valid zip
        with zipfile.ZipFile(custom_target, 'r') as zip_ref:
            assert "config.yaml" in zip_ref.namelist()
            
    finally:
        # Cleanup
        if test_path.exists():
            shutil.rmtree(test_path)

def test_import_project():
    # Create a dummy .gld file in memory
    projects_dir = Path("projects")
    projects_dir.mkdir(exist_ok=True)
    
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'a', zipfile.ZIP_DEFLATED, False) as zip_file:
        zip_file.writestr('config.yaml', 'title: Imported Project')
    
    zip_buffer.seek(0)
    
    try:
        response = client.post(
            "/api/dashboard/import",
            files={"file": ("imported.gld", zip_buffer, "application/octet-stream")}
        )
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        imported_name = response.json()["name"]
        
        imported_path = projects_dir / imported_name
        assert imported_path.is_dir()
        assert (imported_path / "config.yaml").exists()
        assert (imported_path / "config.yaml").read_text() == "title: Imported Project"
        
    finally:
        # Cleanup
        if 'imported_name' in locals():
            shutil.rmtree(projects_dir / imported_name)
