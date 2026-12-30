"""Turns the models' answers into advice. The limits are our own choice, fixed on 30 Dec 2026.

LIGHT: in Experiment 6 one patch, about 1/48 (2%) of the small panel, caused no loss of current we could measure.
"""
import numpy as np

from rule import DETECTOR_MIN, tidy

LIGHT = 0.02      # marks covering less than this share of a panel are "light"
MOST = 0.5        # this share of the panels with more than light marks means "clean now"
CLEANABLE = ("Dirt", "Bird-drop")


def covered(boxes, width, height):
    """How many pixels lie inside a dirt or droppings box. Overlapping boxes count once.
    A box is bigger than the mark in it, so this is a little too high rather than too low."""
    mask = np.zeros((height, width), bool)
    for b in boxes:
        if b["confidence"] >= DETECTOR_MIN and tidy(b["class"]) in CLEANABLE:
            left, top = b["x"] - b["width"] / 2, b["y"] - b["height"] / 2
            mask[max(0, round(top)):round(top + b["height"]), max(0, round(left)):round(left + b["width"])] = True
    return int(mask.sum())


def is_light(panel):
    """True if the only thing on this panel is a small amount of dirt or droppings."""
    return panel["final"] in CLEANABLE and 0 < panel["share"] < LIGHT


def advise(whole, panels):
    """whole and panels hold: final (the answer), agree (do both models say the same?),
    both (do both models see some problem?) and share (how much is covered, 0 to 1).
    Returns a list of (advice name, panel numbers). An empty list of numbers means: seen on the whole photo."""
    numbers = lambda test: [i for i, p in enumerate(panels, 1) if test(p)]
    advice = []

    damage = numbers(lambda p: p["final"] == "Damage")
    if damage or whole["final"] == "Damage":
        sure = any(p["final"] == "Damage" and p["agree"] for p in [whole] + panels)
        advice.append(("DAMAGE_LIKELY" if sure else "DAMAGE_UNSURE", damage))

    snow = numbers(lambda p: p["final"] == "Snow")
    if snow or (whole["final"] == "Snow" and whole["agree"]):
        advice.append(("SNOW", snow))

    heavy = numbers(lambda p: p["share"] >= LIGHT)
    light = numbers(is_light)
    # the classifier saw something but there is no box, so we can't tell how big it is
    no_size = numbers(lambda p: p["final"] in CLEANABLE and p["share"] == 0)
    whole_seen = whole["final"] in CLEANABLE
    whole_big = whole_seen and whole["both"] and whole["share"] >= LIGHT

    if whole_big or (heavy and len(heavy) >= MOST * len(panels)):
        advice.append(("CLEAN_NOW", heavy))
    elif len(heavy) >= 2:
        advice.append(("CLEAN_LATER", heavy))
    elif heavy or no_size:
        advice.append(("CLEAN_RECHECK", heavy + no_size))
    elif whole_seen and (whole["share"] >= LIGHT or whole["share"] == 0 or not panels):
        advice.append(("CLEAN_RECHECK", []))  # only the whole photo shows it, and we aren't sure or can't size it
    elif light or whole_seen:
        advice.append(("CLEAN_LIGHT", light))
    elif not advice:
        advice.append(("CLEAN_RECHECK" if whole["final"] != "Clean" else "CLEAN_NOTHING", []))
    return advice
