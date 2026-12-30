"""Main page: both models check the whole photo, then every single panel, zoomed in. Then the app gives advice."""
import base64
import io
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

import words as w
from cleaning import advise, covered, is_light
from models import ask_both, send
from panels import pick_panels, straighten
from photos import open_photo, show_failure, to_jpeg
from rule import DETECTOR_MIN, detector_answer, second_opinion, tidy

COLOURS = {"Clean": "#15803D", "Dirt": "#C2410C", "Bird-drop": "#7C3AED", "Damage": "#DC2626", "Snow": "#0369A1",
           "Light": "#A16207"}
BOX = {"CLEAN_NOW": st.warning, "CLEAN_LATER": st.warning, "CLEAN_RECHECK": st.info, "CLEAN_LIGHT": st.success,
       "CLEAN_NOTHING": st.success, "DAMAGE_LIKELY": st.error, "DAMAGE_UNSURE": st.warning, "SNOW": st.info}
MOST_PANELS = 40


def find_outlines(jpeg, key):
    """SAM 3 outlines everything in the photo that matches the words 'solar panel'."""
    result = send("https://serverless.roboflow.com/sam3/concept_segment", key, json={"api_key": key,
        "image": {"type": "base64", "value": base64.b64encode(jpeg).decode()},
        "prompts": [{"type": "text", "text": "solar panel"}],
        "output_prob_thresh": 0.5, "format": "polygon"})
    found = []
    for p in result["prompt_results"][0]["predictions"]:
        shapes = [m for m in p["masks"] if len(m) >= 3]
        if shapes:
            found.append((p["confidence"], max(shapes, key=len)))
    return found


def check(jpeg, key):
    """Both models look at one picture, then the fixed rule picks the answer."""
    boxes, label = ask_both(jpeg, key)
    detector, classifier = detector_answer(boxes)[0], tidy(label["top"])
    final, agree, _ = second_opinion(detector, classifier, float(label["confidence"]))
    width, height = Image.open(io.BytesIO(jpeg)).size
    return {"jpeg": jpeg, "boxes": [b for b in boxes if b["confidence"] >= DETECTOR_MIN], "final": final,
            "agree": agree, "both": "Clean" not in (detector, classifier),
            "share": covered(boxes, width, height) / (width * height)}


@st.cache_data(show_spinner=False, max_entries=20)
def check_photo(jpeg, _key):
    """One photo in; out come the panel corners and the answers for the whole photo and for every panel."""
    img = Image.open(io.BytesIO(jpeg))
    corners = pick_panels(find_outlines(jpeg, _key), *img.size)[:MOST_PANELS]
    photo = np.array(img)
    pictures = [to_jpeg(Image.fromarray(straighten(photo, q))) for q in corners]
    with ThreadPoolExecutor(4) as pool:
        whole, *panels = pool.map(lambda p: check(p, _key), [jpeg] + pictures)
    if corners:  # compare the marks with the size of the panels, not with the roof and sky around them
        area = sum(cv2.contourArea(q) for q in corners)
        whole["share"] = min(1, whole["share"] * img.width * img.height / area)
    return corners, whole, panels


def draw_boxes(answer):
    img = Image.open(io.BytesIO(answer["jpeg"])).convert("RGB")
    scale = max(1, 600 / img.width)  # enlarge small pictures so the boxes are easy to see
    img = img.resize((round(img.width * scale), round(img.height * scale)))
    pen, line = ImageDraw.Draw(img), max(3, img.width // 200)
    for b in answer["boxes"]:
        x, y, wide, high = (b[k] * scale for k in ("x", "y", "width", "height"))
        pen.rectangle([x - wide / 2, y - high / 2, x + wide / 2, y + high / 2],
                      outline=COLOURS.get(tidy(b["class"]), "#111827"), width=line)
    return img


def draw_numbers(jpeg, corners, colours):
    img = Image.open(io.BytesIO(jpeg)).convert("RGB")
    scale = max(1, 1200 / img.width)
    img = img.resize((round(img.width * scale), round(img.height * scale)))
    pen = ImageDraw.Draw(img)
    for number, (q, colour) in enumerate(zip(corners, colours), 1):
        points = [tuple(p) for p in (q * scale).tolist()]
        pen.line(points + points[:2], fill=colour, width=max(4, img.width // 250), joint="curve")
        x, y = (q * scale).mean(0)
        height = np.linalg.norm((q[3] + q[2] - q[0] - q[1]) / 2) * scale
        r = max(9, min(img.width / 45, height * 0.3))
        pen.ellipse([x - r, y - r, x + r, y + r], fill=colour)
        pen.text((x, y), str(number), fill="white", font=ImageFont.load_default(size=r * 1.2), anchor="mm")
    return img


def in_words(answer, light=False):
    name = ("Light " if light else "") + answer["final"]
    return w.SEEN[name] + ("" if answer["agree"] or light else w.NOT_SURE)


def clear():
    st.session_state.pop("main_result", None)
    st.session_state["main_turn"] = st.session_state.get("main_turn", 0) + 1  # a new number empties the photo box


st.title(w.MAIN_TITLE)
st.write(w.MAIN_INTRO)

# The result is kept in session_state, so it is still here after a visit to another page.
if "main_result" not in st.session_state:
    # no list of file types here: with one, some Android phones hide the camera and only show the gallery
    file = st.file_uploader(w.MAIN_UPLOAD, key=f"main_photo{st.session_state.get('main_turn', 0)}")
    if file:
        jpeg = open_photo(file)
        try:
            with st.spinner(w.MAIN_BUSY):
                corners, whole, panels = check_photo(jpeg, st.secrets["ROBOFLOW_API_KEY"])
        except Exception as error:
            show_failure(error)
        st.session_state["main_result"] = (corners, whole, panels, advise(whole, panels))
        st.rerun()
else:
    corners, whole, panels, advice = st.session_state["main_result"]
    st.button(w.NEW_PHOTO, on_click=clear, type="primary")

    for name, numbers in advice:
        text = getattr(w, name)
        if numbers:
            text += "\n\n" + w.WHERE_PANELS.format(numbers=", ".join(map(str, numbers)))
        elif name != "CLEAN_NOTHING":
            text += "\n\n" + w.WHERE_WHOLE
        BOX[name](text)
    st.page_link("advice_page.py", label=w.MORE_ADVICE, icon="📋")

    st.subheader(w.PART_WHOLE)
    left, right = st.columns(2)
    left.image(whole["jpeg"], caption=w.YOUR_PHOTO, width="stretch")
    right.image(draw_boxes(whole), caption=w.WHOLE_RESULT.format(result=in_words(whole)), width="stretch")

    st.subheader(w.PART_PANELS)
    if not panels:
        st.info(w.NO_PANELS)
    else:
        light = [is_light(p) for p in panels]
        colours = [COLOURS["Light" if small else p["final"]] for p, small in zip(panels, light)]
        st.image(draw_numbers(whole["jpeg"], corners, colours), width="stretch")
        st.caption(w.PANELS_NOTE)

        st.subheader(w.PART_ZOOM)
        for start in range(0, len(panels), 3):
            for column, i in zip(st.columns(3), range(start, min(start + 3, len(panels)))):
                column.image(draw_boxes(panels[i]), width="stretch")
                column.markdown(f"**{w.PANEL_RESULT.format(number=i + 1, result=in_words(panels[i], light[i]))}**")

with st.expander(w.HOW_TITLE):
    for text in (w.MAIN_HOW_1, w.MAIN_HOW_2, w.DISCLAIMER):
        st.write(text)
