import sys
import os
sys.path.append(os.path.abspath("./backend"))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_machines_endpoint():
    response = client.get("/api/v1/machines")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_materials_endpoint():
    response = client.get("/api/v1/materials")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_analytics_summary_endpoint():
    response = client.get("/api/v1/analytics/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_jobs" in data
    assert "avg_utilization" in data
