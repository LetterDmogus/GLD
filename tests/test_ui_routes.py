from fastapi.testclient import TestClient
from src.gld_next.server import app

client = TestClient(app)

def test_dashboard_route():
    response = client.get("/")
    assert response.status_code == 200
    assert "Glide Dashboard" in response.text
    assert "project-list" in response.text

def test_editor_route():
    response = client.get("/editor")
    assert response.status_code == 200
    assert "GLIDE NEXT - IDE" in response.text
    assert "editor" in response.text
