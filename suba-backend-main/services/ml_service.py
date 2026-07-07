"""
Lightweight ML service.

For portfolio/demo purposes, we generate a small synthetic-but-realistic
dataset and train simple scikit-learn models (Logistic Regression /
Random Forest) at app startup. This keeps the project self-contained
(no external dataset download needed) while still demonstrating a real
train -> predict pipeline. Swap `_generate_synthetic_dataset` for a real
CSV (e.g. Pima Indians Diabetes dataset) if you want production-grade data.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier

_rng = np.random.default_rng(42)

_diabetes_model = None
_lifestyle_model = None


def _generate_diabetes_dataset(n=800):
    age = _rng.integers(18, 80, n)
    bmi = _rng.normal(26, 5, n).clip(15, 45)
    sugar = _rng.normal(110, 30, n).clip(60, 250)
    bp_sys = _rng.normal(120, 15, n).clip(90, 180)
    exercise = _rng.integers(0, 3, n)  # 0 low, 1 moderate, 2 high

    # risk increases with age, bmi, sugar, bp; decreases with exercise
    risk_score = (
        0.02 * age + 0.15 * bmi + 0.04 * sugar + 0.03 * bp_sys - 3 * exercise
    )
    threshold = np.percentile(risk_score, 65)
    y = (risk_score > threshold).astype(int)

    X = np.column_stack([age, bmi, sugar, bp_sys, exercise])
    return X, y


def _generate_lifestyle_dataset(n=800):
    sleep = _rng.normal(6.5, 1.5, n).clip(3, 10)
    water = _rng.normal(2.0, 0.7, n).clip(0.5, 4)
    exercise = _rng.integers(0, 3, n)
    sugar = _rng.normal(110, 30, n).clip(60, 250)

    score = 2 * sleep + 3 * water + 4 * exercise - 0.03 * sugar
    # 0 = Poor, 1 = Average, 2 = Good
    y = np.digitize(score, bins=[np.percentile(score, 33), np.percentile(score, 66)])

    X = np.column_stack([sleep, water, exercise, sugar])
    return X, y


def init_models():
    """Train and cache models once at startup."""
    global _diabetes_model, _lifestyle_model

    X, y = _generate_diabetes_dataset()
    _diabetes_model = RandomForestClassifier(n_estimators=60, max_depth=6, random_state=42)
    _diabetes_model.fit(X, y)

    X2, y2 = _generate_lifestyle_dataset()
    _lifestyle_model = DecisionTreeClassifier(max_depth=5, random_state=42)
    _lifestyle_model.fit(X2, y2)


def classify_bmi(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    return "Obese"


def predict_diabetes_risk(age, bmi, sugar, bp_systolic, exercise_level):
    if _diabetes_model is None:
        init_models()
    exercise_map = {"Low": 0, "Moderate": 1, "High": 2}
    ex = exercise_map.get(exercise_level, 1)
    X = np.array([[age, bmi, sugar, bp_systolic, ex]])
    prob = _diabetes_model.predict_proba(X)[0][1]
    label = "High" if prob > 0.6 else ("Medium" if prob > 0.35 else "Low")
    return {"risk_level": label, "probability": round(float(prob), 3)}


def predict_lifestyle_score(sleep_hours, water_intake_l, exercise_level, blood_sugar):
    if _lifestyle_model is None:
        init_models()
    exercise_map = {"Low": 0, "Moderate": 1, "High": 2}
    ex = exercise_map.get(exercise_level, 1)
    X = np.array([[sleep_hours, water_intake_l, ex, blood_sugar]])
    pred = _lifestyle_model.predict(X)[0]
    labels = {0: "Poor", 1: "Average", 2: "Good"}
    return labels.get(int(pred), "Average")


def compute_bmi(weight_kg, height_cm):
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def compute_health_score(bmi, blood_sugar, bp_systolic, exercise_level, sleep_hours, water_intake_l):
    """A simple, explainable weighted score 0-100 (higher = healthier)."""
    score = 100.0
    # BMI penalty
    if bmi < 18.5 or bmi >= 30:
        score -= 20
    elif bmi >= 25:
        score -= 10

    # Blood sugar penalty
    if blood_sugar > 140:
        score -= 20
    elif blood_sugar > 110:
        score -= 10

    # Blood pressure penalty
    if bp_systolic > 140:
        score -= 15
    elif bp_systolic > 130:
        score -= 7

    # Exercise bonus/penalty
    exercise_adj = {"Low": -10, "Moderate": 0, "High": 8}
    score += exercise_adj.get(exercise_level, 0)

    # Sleep
    if sleep_hours < 6 or sleep_hours > 9:
        score -= 8

    # Water
    if water_intake_l < 1.5:
        score -= 7

    return round(max(0, min(100, score)), 1)


def generate_suggestions(bmi_category, risk_level, exercise_level, sleep_hours, water_intake_l):
    tips = []

    if bmi_category in ("Overweight", "Obese"):
        tips.append("Aim for a modest calorie deficit and prioritize whole foods over processed snacks.")
    elif bmi_category == "Underweight":
        tips.append("Consider nutrient-dense meals with healthy fats and adequate protein to reach a healthy weight.")
    else:
        tips.append("Your BMI is in a healthy range — keep up your current eating habits.")

    if risk_level in ("Medium", "High"):
        tips.append("Your risk indicators suggest scheduling a check-up with a doctor for proper screening.")

    if exercise_level == "Low":
        tips.append("Try adding 20-30 minutes of brisk walking or light cardio, 4-5 days a week.")

    if sleep_hours < 7:
        tips.append("Aim for 7-9 hours of sleep — consistent sleep supports blood sugar and weight regulation.")

    if water_intake_l < 2:
        tips.append("Increase water intake to around 2-2.5 liters a day.")

    tips.append("This information is for educational purposes only. Please consult a qualified doctor for medical advice.")
    return tips
