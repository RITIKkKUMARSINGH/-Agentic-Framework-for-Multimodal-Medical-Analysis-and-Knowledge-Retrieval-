"""Basic API tests."""

import pytest
from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    # Root should serve HTML
    assert "text/html" in response.headers.get("content-type", "")


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code in [200, 503]
    data = response.json()
    assert "status" in data
    assert "services" in data


def test_query_text_empty():
    """Test text query with empty input."""
    response = client.post(
        "/api/v1/query/text",
        json={"query": "", "user_id": "test"}
    )
    # Should return 200 with validation error message or 422 validation error
    assert response.status_code in [200, 422]


def test_query_text_valid():
    """Test text query with valid input."""
    response = client.post(
        "/api/v1/query/text",
        json={"query": "What is diabetes?", "user_id": "test"}
    )
    # Should process the query
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "confidence_score" in data


def test_document_list():
    """Test document listing."""
    response = client.get("/api/v1/documents")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
    assert "total_count" in data


def test_patients_list():
    """Test patients listing."""
    response = client.get("/api/v1/patients")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_statistics():
    """Test statistics endpoint."""
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert "total_chunks" in data
