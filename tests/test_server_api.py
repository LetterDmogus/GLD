from fastapi.testclient import TestClient
from src.gld_next.server import app

client = TestClient(app)

def test_get_projects_list():
    response = client.get("/api/dashboard/projects")
    assert response.status_code == 200
    assert "projects" in response.json()
