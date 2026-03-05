"""Test the structure and value ranges of the JSON response."""

import io
import numpy as np
import cv2


def _make_image():
    img = np.ones((300, 300, 3), dtype=np.uint8) * 200
    cv2.circle(img, (150, 150), 8, (0, 0, 0), -1)
    _, buf = cv2.imencode(".png", img)
    return buf.tobytes()


def test_response_has_required_keys(client):
    """Response JSON must contain the three required keys."""
    data = {"image": (io.BytesIO(_make_image()), "sample.png")}
    resp = client.post("/analyze", data=data, content_type="multipart/form-data")
    body = resp.get_json()
    for key in ("particles_detected", "contamination_level", "water_safety"):
        assert key in body, f"Missing key: {key}"


def test_contamination_values(client):
    """contamination_level must be one of the allowed values."""
    data = {"image": (io.BytesIO(_make_image()), "sample.png")}
    resp = client.post("/analyze", data=data, content_type="multipart/form-data")
    body = resp.get_json()
    assert body["contamination_level"] in ("Low", "Moderate", "High")


def test_water_safety_values(client):
    """water_safety must be one of the allowed values."""
    data = {"image": (io.BytesIO(_make_image()), "sample.png")}
    resp = client.post("/analyze", data=data, content_type="multipart/form-data")
    body = resp.get_json()
    assert body["water_safety"] in ("Safe", "Needs Testing", "Unsafe")


def test_contours_in_response(client):
    """Response should include contour data for frontend overlay."""
    data = {"image": (io.BytesIO(_make_image()), "sample.png")}
    resp = client.post("/analyze", data=data, content_type="multipart/form-data")
    body = resp.get_json()
    assert "contours" in body
    assert isinstance(body["contours"], list)
    if body["contours"]:
        c = body["contours"][0]
        assert "x" in c and "y" in c and "radius" in c
