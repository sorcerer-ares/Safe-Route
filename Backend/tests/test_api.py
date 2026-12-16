from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_health_check():
    """Verify that the health check endpoint returns 200 OK."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_reports():
    """Verify GET /api/reports and GET /reports return a list without error."""
    resp1 = client.get("/api/reports")
    assert resp1.status_code == 200
    assert isinstance(resp1.json(), list)

    resp2 = client.get("/reports")
    assert resp2.status_code == 200
    assert isinstance(resp2.json(), list)


def test_get_zones():
    """Verify GET /api/zones returns a list without 404 error."""
    response = client.get("/api/zones")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_report():
    """Verify POST /api/reports creates a valid hazard zone payload."""
    payload = {
        "category": "poor_lighting",
        "description": "Street lights broken along main avenue",
        "latitude": 28.6280,
        "longitude": 77.2090,
    }
    response = client.post("/api/reports", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "zone" in data
    assert data["zone"]["type"] == "unsafe"
    assert len(data["zone"]["polygon"]) >= 5


def test_plan_routes():
    """Verify POST /api/plan-routes returns safest, moderate, and fastest route geometries."""
    payload = {
        "origin_name": "Connaught Place",
        "destination_name": "India Gate",
        "origin_coords": [28.6315, 77.2167],
        "destination_coords": [28.6129, 77.2295],
    }
    response = client.post("/api/plan-routes", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "routes" in data
    routes = data["routes"]
    assert "safest" in routes
    assert "moderate" in routes
    assert "fastest" in routes

    for role in ["safest", "moderate", "fastest"]:
        route = routes[role]
        assert "path" in route
        assert "score" in route
        assert "distance" in route
        assert "duration" in route
        assert len(route["path"]) >= 2
