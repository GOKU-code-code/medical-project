"""
Lightweight NLP service. Uses a rule-based knowledge base for explaining
medical terms (fast, deterministic, no GPU needed) with an optional small
Hugging Face transformer hook for more natural phrasing if installed.
"""

DISCLAIMER = "This information is for educational purposes only. Please consult a qualified doctor for medical advice."

KNOWLEDGE_BASE = {
    "hemoglobin": (
        "Hemoglobin is the protein in red blood cells that carries oxygen from your lungs "
        "to the rest of your body. Low hemoglobin can indicate anemia, while high levels can "
        "be linked to dehydration or other conditions."
    ),
    "bmi": (
        "BMI (Body Mass Index) is a simple measure that estimates whether your weight is "
        "healthy for your height. It's calculated as weight (kg) divided by height (m) squared. "
        "It's a screening tool, not a diagnosis."
    ),
    "wbc": (
        "White Blood Cells (WBC) are part of your immune system and help fight infections. "
        "High WBC can suggest infection or inflammation; low WBC can suggest a weakened immune response."
    ),
    "platelet": (
        "Platelets help your blood clot to stop bleeding. Low platelet counts can increase "
        "bleeding risk, while high counts may be linked to inflammation or other conditions."
    ),
    "glucose": (
        "Blood glucose (sugar) is your body's main energy source. Consistently high glucose "
        "levels can be an early sign of prediabetes or diabetes."
    ),
    "cholesterol": (
        "Cholesterol is a fat-like substance in your blood. LDL ('bad' cholesterol) can build up "
        "in arteries, while HDL ('good' cholesterol) helps remove it."
    ),
    "blood pressure": (
        "Blood pressure measures the force of blood against your artery walls. It's given as "
        "systolic/diastolic — consistently high readings increase risk of heart disease."
    ),
}

IRON_RICH_FOODS = [
    "Spinach and other leafy greens", "Red meat and poultry", "Lentils and beans",
    "Pumpkin seeds", "Tofu", "Fortified cereals", "Dark chocolate (in moderation)",
]


def explain_term(term):
    term = term.lower().strip()
    for key, explanation in KNOWLEDGE_BASE.items():
        if key in term:
            return f"{explanation}\n\n{DISCLAIMER}"
    return None


def foods_for_iron():
    return "Foods that can help improve iron levels include:\n- " + "\n- ".join(IRON_RICH_FOODS) + f"\n\n{DISCLAIMER}"


def high_sugar_advice():
    return (
        "If your blood sugar is high, consider: reducing refined carbs and sugary drinks, "
        "increasing physical activity, staying hydrated, and monitoring your levels regularly. "
        "If readings stay high or you feel unwell (excessive thirst, fatigue, blurred vision), "
        "seek medical attention promptly.\n\n" + DISCLAIMER
    )


def explain_report_summary(findings):
    """Turn structured blood-value findings into a friendly explanation."""
    if not findings:
        return f"No values could be matched to known parameters.\n\n{DISCLAIMER}"

    lines = []
    for f in findings:
        status = f["status"]
        if status == "Normal":
            lines.append(f"- {f['parameter_name']}: {f['value']} {f['unit']} — within the normal range.")
        else:
            lines.append(
                f"- {f['parameter_name']}: {f['value']} {f['unit']} — this is {status.lower()} "
                f"(normal range: {f['reference_low']}-{f['reference_high']} {f['unit']})."
            )
    return "\n".join(lines) + f"\n\n{DISCLAIMER}"
