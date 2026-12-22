"""SolarSnap second-opinion rule. Fixed on 22 Dec 2026, before the students' own photos were scored.

Detector   = LBF model (draws boxes). Its answer is its most confident box of 35% or more.
             No box means Clean.
Classifier = LF v2 model (names the whole photo). Its answer is its top class.
"""

DETECTOR_MIN = 0.35    # best threshold on the detector's VALIDATION photos (Experiment 5)
CLASSIFIER_SURE = 0.90 # how sure the classifier must be to overrule a "Clean" from the detector

CLASSES = ["Clean", "Dirt", "Bird-drop", "Damage", "Snow"]


def tidy(name):
    """'bird_drop', 'Bird-drop' and 'bird drop' all become 'Bird-drop'."""
    name = str(name).strip().lower().replace("_", "-").replace(" ", "-")
    return name[:1].upper() + name[1:]


def detector_answer(boxes):
    boxes = [b for b in boxes if b["confidence"] >= DETECTOR_MIN]
    if not boxes:
        return "Clean", None
    best = max(boxes, key=lambda b: b["confidence"])
    return tidy(best["class"]), best["confidence"]


def second_opinion(detector, classifier, classifier_conf):
    """Returns (final answer, do the models agree?, reason in plain English)."""
    if detector == classifier:
        return detector, True, "Both models gave the same answer."
    if detector == "Clean" and classifier_conf > CLASSIFIER_SURE:
        return classifier, False, (
            "The detector found nothing, but the classifier is more than 90% sure "
            "there is a problem, so we follow the classifier.")
    return detector, False, (
        "The models disagree, so we follow the detector, "
        "which was the more accurate model in our tests.")
