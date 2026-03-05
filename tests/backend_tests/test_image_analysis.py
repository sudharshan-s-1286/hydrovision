"""Test image upload and analysis endpoint."""

import io
import numpy as np
import cv2


def _make_test_image(dots: int = 15):
    """Create a synthetic microscope-style test image with known dots."""
    img = np.ones((400, 400, 3), dtype=np.uint8) * 220  # light gray bg
    rng = np.random.RandomState(42)
    for _ in range(dots):
        cx = rng.randint(30, 370)
        cy = rng.randint(30, 370)
        r = rng.randint(4, 10)
        cv2.circle(img, (cx, cy), r, (10, 10, 10), -1)
    _, buf = cv2.imencode(".png", img)
    return buf.tobytes()


def test_analyze_returns_particles(client):
    """Uploading a valid image should return particle count >= 0."""
    img_bytes = _make_test_image(15)
    data = {"image": (io.BytesIO(img_bytes), "test_sample.png")}
    resp = client.post("/analyze", data=data, content_type="multipart/form-data")
    assert resp.status_code == 200
    body = resp.get_json()
    assert "particles_detected" in body
    assert isinstance(body["particles_detected"], int)
    assert body["particles_detected"] >= 0


def test_analyze_zero_particles(client):
    """A blank white image should yield 0 particles."""
    img = np.ones((200, 200, 3), dtype=np.uint8) * 255
    _, buf = cv2.imencode(".png", img)
    data = {"image": (io.BytesIO(buf.tobytes()), "blank.png")}
    resp = client.post("/analyze", data=data, content_type="multipart/form-data")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["particles_detected"] == 0
    assert body["contamination_level"] == "Low"
    assert body["water_safety"] == "Safe"
