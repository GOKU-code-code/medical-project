"""
Lightweight computer-vision fracture screening.

This uses classical OpenCV image processing (contrast enhancement, edge
detection, contour irregularity analysis) as a beginner-friendly stand-in
for a full deep-learning fracture-detection model. It is NOT a diagnostic
tool — it demonstrates the CV pipeline end-to-end for a portfolio project.

To upgrade: swap `_analyze_edges` with inference from a small pretrained
CNN (e.g. a MobileNet fine-tuned on a public fracture dataset).
"""
import cv2
import numpy as np


def analyze_xray(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Could not read the uploaded image. Please upload a valid PNG/JPG X-ray.")

    # Resize for consistent processing
    img = cv2.resize(img, (512, 512))

    # Enhance contrast (CLAHE) to make bone edges clearer
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    enhanced = clahe.apply(img)

    # Denoise then detect edges
    blurred = cv2.GaussianBlur(enhanced, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)

    # Find contours — irregular / sharp discontinuities can hint at fracture lines
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

    irregular_score = 0.0
    fracture_box = None
    max_irregularity = 0.0

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 40:
            continue
        perimeter = cv2.arcLength(cnt, True)
        if perimeter == 0:
            continue
        # High perimeter-to-area ratio => jagged, irregular shape (heuristic
        # proxy for a possible fracture line vs. a smooth natural bone edge)
        irregularity = (perimeter ** 2) / (4 * np.pi * area)
        if irregularity > max_irregularity:
            max_irregularity = irregularity
            x, y, w, h = cv2.boundingRect(cnt)
            fracture_box = (x, y, w, h)

    # Normalize irregularity into a 0-1 "confidence" style score
    confidence = min(max_irregularity / 15.0, 1.0)
    fracture_detected = confidence > 0.45

    # Draw the highlighted region on a color copy for display
    display_img = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)
    if fracture_box:
        x, y, w, h = fracture_box
        color = (0, 0, 255) if fracture_detected else (0, 200, 0)
        cv2.rectangle(display_img, (x, y), (x + w, y + h), color, 2)

    if fracture_detected:
        explanation = (
            f"The analysis detected an irregular bone-edge pattern in the highlighted region "
            f"(confidence {round(confidence * 100)}%), which can be consistent with a possible fracture. "
            f"This is a lightweight screening tool, not a diagnosis — please have a radiologist confirm."
        )
    else:
        explanation = (
            f"No strongly irregular bone-edge patterns were detected (confidence of fracture: "
            f"{round(confidence * 100)}%). The bone structure appears relatively smooth and continuous. "
            f"This is a screening tool, not a diagnosis — consult a doctor if you have symptoms."
        )

    return {
        "fracture_detected": bool(fracture_detected),
        "confidence_score": round(float(confidence), 3),
        "explanation": explanation,
        "display_image": display_img,
    }
