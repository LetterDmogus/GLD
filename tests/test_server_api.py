from fastapi.testclient import TestClient
from src.gld_next.server import app

client = TestClient(app)

def test_get_projects_list():
    response = client.get("/api/dashboard/projects")
    assert response.status_code == 200
    assert "projects" in response.json()

def test_open_folder_project(tmp_path):
    # Setup a folder project in 'projects/' for the test
    # Note: TestClient uses the real app which looks at real 'projects/'
    # We should probably mock the projects dir or be careful.
    # For now, let's assume 'projects/' exists and we can create a temp one.
    import os
    if not os.path.exists("projects"):
        os.makedirs("projects")
    
    test_proj = "test_folder_proj"
    test_path = os.path.join("projects", test_proj)
    if not os.path.exists(test_path):
        os.makedirs(test_path)
    
    response = client.post(f"/api/dashboard/open/{test_proj}")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["redirect"] == "/editor"
    
    # Cleanup
    import shutil
    shutil.rmtree(test_path)
