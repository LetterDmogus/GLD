from src.gld_next.routes_dashboard import router as dashboard_router
from src.gld_next.routes_editor import router as editor_router

def test_router_prefixes():
    assert dashboard_router.prefix == "/api/dashboard"
    assert editor_router.prefix == "/api"
