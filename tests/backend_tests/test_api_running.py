"""Test that the Flask API is running and healthy."""


def test_health_endpoint(client):
    """GET /health should return 200 with status ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"


def test_analyze_rejects_no_image(client):
    """POST /analyze without an image should return 400."""
    resp = client.post("/analyze")
    assert resp.status_code == 400
