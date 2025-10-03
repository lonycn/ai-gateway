"""
Tests for main application
"""
import pytest
from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_app_metadata(client: TestClient):
    """Test application metadata"""
    response = client.get("/docs")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_health_check_async(async_client):
    """Test health check endpoint asynchronously"""
    response = await async_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
