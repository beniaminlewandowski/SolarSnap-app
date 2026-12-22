"""SolarSnap website: one photo in, two AI models, one clear answer."""
import base64
import io

import requests
import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps

from rule import DETECTOR_MIN, detector_answer, second_opinion, tidy

try:  # lets iPhone HEIC photos open
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

ADVICE = {
    "Clean": ("Healthy", "No problem found. Check again in a few months, or if your power output drops."),
    "Dirt": ("Needs cleaning", "Dirt is blocking some light. Rain may clear light dust. If it is still there after rain, have the panel cleaned."),
    "Bird-drop": ("Needs cleaning", "Bird droppings shade the cells under them and often stay on after rain. Have the panel cleaned."),
    "Snow": ("Needs cleaning", "Snow is covering the panel. It usually melts or slides off by itself. Check again when it has gone."),
    "Damage": ("Needs inspection", "This may be damage. Do not touch the panel. Ask a qualified solar installer to inspect it."),
}
BOX_COLOURS = {"Dirt": "#C2410C", "Bird-drop": "#7C3AED", "Damage": "#DC2626", "Snow": "#0369A1"}


def prepare(file):
    """Turn the photo the right way up and shrink very large ones."""
    img = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    img.thumbnail((2048, 2048))
    return img


def find_predictions(result):
    """Pick the two models' answers out of the workflow result, whatever the outputs were named."""
    boxes, classifier = None, None
    todo = [result]
    while todo:
        item = todo.pop()
        if isinstance(item, list):
            todo.extend(item)
        elif isinstance(item, dict):
            preds = item.get("predictions")
            if "top" in item:
                classifier = item
            elif isinstance(preds, list) and all("x" in p for p in preds):
                boxes = preds
            else:
                todo.extend(item.values())
    if boxes is None or classifier is None:
        raise ValueError("The workflow did not return both models' answers. Check its outputs.")
    return boxes, classifier


@st.cache_data(show_spinner=False, max_entries=50)
def ask_models(jpeg):
    s = st.secrets
    url = f"https://serverless.roboflow.com/{s['WORKSPACE']}/workflows/{s['WORKFLOW_ID']}"
    body = {
        "api_key": s["ROBOFLOW_API_KEY"],
        "inputs": {"image": {"type": "base64", "value": base64.b64encode(jpeg).decode()}},
    }
    reply = requests.post(url, json=body, timeout=90)
    if reply.status_code != 200:
        # Never show the raw request, because it contains the key.
        raise RuntimeError(f"Roboflow replied with error {reply.status_code}: {reply.text[:200]}")
    return find_predictions(reply.json()["outputs"])


def draw_boxes(img, boxes):
    img = img.copy()
    pen = ImageDraw.Draw(img)
    line = max(3, img.width // 200)
    font = ImageFont.load_default(size=max(16, img.width // 32))
    for b in boxes:
        if b["confidence"] < DETECTOR_MIN:
            continue
        name = tidy(b["class"])
        colour = BOX_COLOURS.get(name, "#111827")
        x, y = b["x"] - b["width"] / 2, b["y"] - b["height"] / 2
        pen.rectangle([x, y, x + b["width"], y + b["height"]], outline=colour, width=line)
        label = f"{name} {b['confidence']:.0%}"
        left, top, right, bottom = pen.textbbox((0, 0), label, font=font)
        w, h = right + 12, bottom + 8
        lx = max(0, min(x, img.width - w))
        ly = y - h if y >= h else y
        pen.rectangle([lx, ly, lx + w, ly + h], fill=colour)
        pen.text((lx + 6, ly + 2), label, fill="white", font=font)
    return img


st.set_page_config(page_title="SolarSnap", page_icon="☀️")
st.title("SolarSnap")
st.write("Take a photo of a solar panel. Two AI models check it and give you one answer.")
st.caption("Stay on the ground. Never climb onto a roof to take a photo.")

file = st.file_uploader("Panel photo", type=["jpg", "jpeg", "png", "webp", "heic"])

if file:
    try:
        photo = prepare(file)
    except Exception:
        st.error("This photo could not be opened. Please try a JPG or PNG.")
        st.stop()
    buffer = io.BytesIO()
    photo.save(buffer, "JPEG", quality=95)
    try:
        with st.spinner("Two models are checking your panel..."):
            boxes, cls = ask_models(buffer.getvalue())
    except Exception as error:
        st.error("The check did not work. Please try again in a minute.")
        st.caption(str(error)[:300] if isinstance(error, (RuntimeError, ValueError)) else type(error).__name__)
        st.stop()

    det, det_conf = detector_answer(boxes)
    classifier, cls_conf = tidy(cls["top"]), float(cls["confidence"])
    final, agree, reason = second_opinion(det, classifier, cls_conf)
    status, advice = ADVICE[final]

    if agree:
        show = {"Healthy": st.success, "Needs cleaning": st.warning, "Needs inspection": st.error}[status]
        show(f"### {status}\n**Found: {final}.** {advice}")
    else:
        st.info(f"### Not sure. Most likely: {status}\n**Best guess: {final}.** "
                "The two models disagree. Take another photo, closer and without glare, to check.")

    st.image(draw_boxes(photo, boxes))

    left, right = st.columns(2)
    left.metric("Model 1: detector", det, f"{det_conf:.0%} sure" if det_conf else "no problem found",
                delta_color="off", delta_arrow="off")
    right.metric("Model 2: classifier", classifier, f"{cls_conf:.0%} sure", delta_color="off", delta_arrow="off")
    st.write(reason)

with st.expander("How it works"):
    st.write(
        "The detector looks for problems and draws a box around each one. The classifier looks at the "
        "whole photo and picks one label. When they agree, you get a clear answer. When they disagree, "
        "a fixed rule picks the most likely answer and the app asks for another photo.")
    st.write("SolarSnap is a school science project. It can be wrong and does not replace an inspection by an installer.")
