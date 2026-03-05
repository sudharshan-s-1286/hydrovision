import os
import logging
import datetime
import numpy as np
import cv2
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------------------------
# Logging Setup
# ---------------------------------------------------------------------------
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

detection_logger = logging.getLogger("detection")
detection_logger.setLevel(logging.INFO)

file_handler = logging.FileHandler(os.path.join(LOG_DIR, "detection_log.txt"))
file_handler.setFormatter(logging.Formatter("%(message)s"))
detection_logger.addHandler(file_handler)


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------
def classify(particles: int):
    """Return (contamination_level, water_safety) based on particle count."""
    if particles <= 10:
        return "Low", "Safe"
    elif particles <= 25:
        return "Moderate", "Needs Testing"
    else:
        return "High", "Unsafe"


def process_image(file_bytes: bytes):
    """Run the OpenCV detection pipeline and return results dict."""
    # Decode image from bytes
    np_arr = np.frombuffer(file_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if img is None:
        return None

    # Processing pipeline
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (11, 11), 0)
    _, thresh = cv2.threshold(blurred, 127, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Filter out very tiny noise contours (area < 5 px)
    contours = [c for c in contours if cv2.contourArea(c) >= 5]

    particles = len(contours)
    contamination, safety = classify(particles)

    # Build simplified contour coordinates for frontend overlay
    contour_circles = []
    for c in contours:
        (x, y), radius = cv2.minEnclosingCircle(c)
        contour_circles.append({
            "x": int(x),
            "y": int(y),
            "radius": max(int(radius), 3),
        })

    return {
        "particles_detected": particles,
        "contamination_level": contamination,
        "water_safety": safety,
        "contours": contour_circles,
        "image_width": img.shape[1],
        "image_height": img.shape[0],
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/analyze", methods=["POST"])
def analyze():
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    file_bytes = file.read()
    result = process_image(file_bytes)

    if result is None:
        return jsonify({"error": "Could not decode image"}), 400

    # Log the detection
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    detection_logger.info(
        f"{timestamp} | {file.filename} | {result['particles_detected']} | {result['contamination_level']}"
    )

    return jsonify(result)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
