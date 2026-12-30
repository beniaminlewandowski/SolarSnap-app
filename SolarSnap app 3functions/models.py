"""Asks SolarSnap's two AI models about one picture. Every page uses this file.

These are the final models from Experiment 10 (30 Dec 2026), trained on whole photos and on single panels.
"""
import base64
from concurrent.futures import ThreadPoolExecutor

import requests

DETECTOR = "solarsnap/detector-set-2-rfdetr-small-t1"      # looks for problems and draws boxes (640x640)
CLASSIFIER = "solarsnap/classifier-set-2-convnext_tiny-t1"  # gives the whole picture one label (448x448)


def send(url, key, **what):
    """Send one picture to Roboflow. Never shows the raw request, because it contains the key."""
    try:
        reply = requests.post(url, timeout=90, **what)
    except requests.RequestException as error:
        raise RuntimeError(f"Could not reach Roboflow ({type(error).__name__}).") from None
    if reply.status_code != 200:
        raise RuntimeError(f"Roboflow replied with error {reply.status_code}: {reply.text[:200].replace(key, '***')}")
    return reply.json()


def ask_one(model, jpeg, key):
    return send(f"https://serverless.roboflow.com/{model}", key, params={"api_key": key, "confidence": 0.05},
                data=base64.b64encode(jpeg), headers={"Content-Type": "application/json"})


def ask_both(jpeg, key):
    """Returns (the detector's boxes, the classifier's answer) for one picture."""
    with ThreadPoolExecutor(2) as pool:
        boxes = pool.submit(ask_one, DETECTOR, jpeg, key)
        label = pool.submit(ask_one, CLASSIFIER, jpeg, key)
        boxes, label = boxes.result(), label.result()
    if "predictions" not in boxes or "top" not in label:
        raise RuntimeError("Roboflow did not return both models' answers.")
    return boxes["predictions"], label
