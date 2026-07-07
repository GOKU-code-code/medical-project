from . import nlp_service


def get_response(message):
    msg = message.lower().strip()

    if "hemoglobin" in msg:
        return nlp_service.explain_term("hemoglobin")
    if "bmi" in msg:
        return nlp_service.explain_term("bmi")
    if "white blood" in msg or "wbc" in msg:
        return nlp_service.explain_term("wbc")
    if "platelet" in msg:
        return nlp_service.explain_term("platelet")
    if "cholesterol" in msg:
        return nlp_service.explain_term("cholesterol")
    if "blood pressure" in msg:
        return nlp_service.explain_term("blood pressure")
    if "iron" in msg and ("food" in msg or "eat" in msg):
        return nlp_service.foods_for_iron()
    if "sugar" in msg and ("high" in msg or "what should i do" in msg):
        return nlp_service.high_sugar_advice()
    if "glucose" in msg or ("sugar" in msg and "what is" in msg):
        return nlp_service.explain_term("glucose")

    return (
        "I can help explain common health terms and report values — try asking things like "
        "\"What is Hemoglobin?\", \"What is BMI?\", \"What foods improve iron?\", or "
        "\"What should I do if my sugar is high?\"\n\n" + nlp_service.DISCLAIMER
    )
