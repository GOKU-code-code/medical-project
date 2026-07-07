"""
OCR service: extracts raw text from an uploaded blood report (PDF or image)
using pdfplumber (for text-based PDFs) or EasyOCR (for images / scanned PDFs),
then parses known blood-parameter patterns out of the text.
"""
import re
import os

_easyocr_reader = None

# Reference ranges for common CBC / basic blood-panel parameters.
# (low, high, unit) — simplified, general adult ranges for demo purposes.
REFERENCE_RANGES = {
    "Hemoglobin": (13.0, 17.0, "g/dL"),
    "WBC": (4000, 11000, "cells/uL"),
    "RBC": (4.5, 5.9, "million/uL"),
    "Platelet Count": (150000, 450000, "/uL"),
    "Glucose": (70, 110, "mg/dL"),
    "Fasting Blood Sugar": (70, 100, "mg/dL"),
    "Cholesterol": (0, 200, "mg/dL"),
    "HDL": (40, 60, "mg/dL"),
    "LDL": (0, 100, "mg/dL"),
    "Triglycerides": (0, 150, "mg/dL"),
    "Hematocrit": (38.0, 50.0, "%"),
    "Creatinine": (0.6, 1.3, "mg/dL"),
}

# Regex-friendly aliases mapped to canonical parameter names
ALIASES = {
    "hemoglobin": "Hemoglobin", "hb": "Hemoglobin",
    "wbc": "WBC", "white blood cell": "WBC", "white blood cells": "WBC",
    "rbc": "RBC", "red blood cell": "RBC", "red blood cells": "RBC",
    "platelet": "Platelet Count", "platelet count": "Platelet Count", "platelets": "Platelet Count",
    "glucose": "Glucose", "blood glucose": "Glucose",
    "fasting blood sugar": "Fasting Blood Sugar", "fbs": "Fasting Blood Sugar",
    "cholesterol": "Cholesterol", "total cholesterol": "Cholesterol",
    "hdl": "HDL", "hdl cholesterol": "HDL",
    "ldl": "LDL", "ldl cholesterol": "LDL",
    "triglycerides": "Triglycerides",
    "hematocrit": "Hematocrit", "hct": "Hematocrit",
    "creatinine": "Creatinine",
}


def _get_reader():
    global _easyocr_reader
    if _easyocr_reader is None:
        import easyocr
        _easyocr_reader = easyocr.Reader(["en"], gpu=False)
    return _easyocr_reader


def extract_text(file_path):
    """Extract raw text from a PDF or image file."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        text = ""
        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    text += page_text + "\n"
        except Exception:
            text = ""

        if text.strip():
            return text

        # Fall back to OCR (scanned PDF) — convert first page isn't handled
        # here to keep dependencies light; recommend image upload instead.
        return ""

    else:
        reader = _get_reader()
        results = reader.readtext(file_path, detail=0)
        return "\n".join(results)


def parse_blood_values(raw_text):
    """
    Scan extracted text for known parameter names followed by a numeric value,
    and classify each against reference ranges.
    """
    findings = []
    lowered = raw_text.lower()

    # Pattern: parameter name ... number (with optional decimal)
    number_pattern = r"([0-9]+(?:\.[0-9]+)?)"

    for alias, canonical in ALIASES.items():
        if canonical in [f["parameter_name"] for f in findings]:
            continue
        # search for "alias ... number" within ~40 chars
        match = re.search(re.escape(alias) + r".{0,40}?" + number_pattern, lowered)
        if match:
            try:
                value = float(match.group(1))
            except ValueError:
                continue

            low, high, unit = REFERENCE_RANGES.get(canonical, (None, None, ""))
            if low is not None and value < low:
                status = "Low"
            elif high is not None and value > high:
                status = "High"
            else:
                status = "Normal"

            findings.append({
                "parameter_name": canonical,
                "value": value,
                "unit": unit,
                "reference_low": low,
                "reference_high": high,
                "status": status,
            })

    return findings


def summarize_findings(findings):
    if not findings:
        return "No recognizable blood parameters were found in this report. Try uploading a clearer image or a standard lab report format."

    abnormal = [f for f in findings if f["status"] != "Normal"]
    if not abnormal:
        return f"All {len(findings)} detected values are within the normal range. Great job maintaining your health!"

    parts = [f"{f['parameter_name']} is {f['status'].lower()} ({f['value']} {f['unit']})" for f in abnormal]
    return (
        f"Out of {len(findings)} detected values, {len(abnormal)} are outside the normal range: "
        + "; ".join(parts) + ". Please consult a doctor for a full interpretation."
    )
