"""SolarSnap, panel by panel (Experiment 10): both models check the whole photo,
then every single panel, zoomed in."""
import base64
import io
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps

from models import ask_both, send
from panels import pick_panels, straighten
from rule import DETECTOR_MIN, detector_answer, second_opinion, tidy

try:  # lets iPhone HEIC photos open
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

COLOURS = {"Clean": "#15803D", "Dirt": "#C2410C", "Bird-drop": "#7C3AED", "Damage": "#DC2626", "Snow": "#0369A1"}
WORDS = {"Clean": "nothing found", "Dirt": "dirt seen", "Bird-drop": "droppings seen",
         "Damage": "possible damage", "Snow": "snow seen"}
MOST_PANELS = 40


def to_jpeg(img):
    buffer = io.BytesIO()
    img.save(buffer, "JPEG", quality=95)
    return buffer.getvalue()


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
    detector, _ = detector_answer(boxes)
    final, agree, _ = second_opinion(detector, tidy(label["top"]), float(label["confidence"]))
    return [b for b in boxes if b["confidence"] >= DETECTOR_MIN], final, agree


@st.cache_data(show_spinner=False, max_entries=20)
def check_photo(jpeg, _key):
    """One photo in; out come the panel corners and the answer for the whole photo and for every panel."""
    img = Image.open(io.BytesIO(jpeg))
    corners = pick_panels(find_outlines(jpeg, _key), *img.size)[:MOST_PANELS]
    photo = np.array(img)
    pictures = [to_jpeg(Image.fromarray(straighten(photo, q))) for q in corners]
    with ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda p: check(p, _key), [jpeg] + pictures))
    return corners, pictures, answers[0], answers[1:]


def draw_boxes(jpeg, boxes):
    img = Image.open(io.BytesIO(jpeg)).convert("RGB")
    scale = max(1, 600 / img.width)  # enlarge small pictures so the boxes are easy to see
    img = img.resize((round(img.width * scale), round(img.height * scale)))
    pen, line = ImageDraw.Draw(img), max(3, img.width // 200)
    for b in boxes:
        x, y, w, h = (b[k] * scale for k in ("x", "y", "width", "height"))
        pen.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], outline=COLOURS.get(tidy(b["class"]), "#111827"), width=line)
    return img


def draw_numbers(jpeg, corners, finals):
    img = Image.open(io.BytesIO(jpeg)).convert("RGB")
    scale = max(1, 1200 / img.width)
    img = img.resize((round(img.width * scale), round(img.height * scale)))
    pen = ImageDraw.Draw(img)
    for number, (q, final) in enumerate(zip(corners, finals), 1):
        points = [tuple(p) for p in (q * scale).tolist()]
        pen.line(points + points[:2], fill=COLOURS[final], width=max(4, img.width // 250), joint="curve")
        x, y = (q * scale).mean(0)
        height = np.linalg.norm((q[3] + q[2] - q[0] - q[1]) / 2) * scale
        r = max(9, min(img.width / 45, height * 0.3))
        pen.ellipse([x - r, y - r, x + r, y + r], fill=COLOURS[final])
        pen.text((x, y), str(number), fill="white", font=ImageFont.load_default(size=r * 1.2), anchor="mm")
    return img


st.set_page_config(page_title="SolarSnap: every panel", page_icon="☀️")
st.markdown("<style>[data-testid=stMainBlockContainer]{max-width:1100px}</style>", unsafe_allow_html=True)
st.title("Check every panel")
st.write("Take one photo of all your panels. SolarSnap finds each panel, zooms in on it and checks it separately.")
st.caption("Stay on the ground. Never climb onto a roof to take a photo.")

file = st.file_uploader("Photo of your panels", type=["jpg", "jpeg", "png", "webp", "heic"])

if file:
    try:
        photo = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
        photo.thumbnail((2048, 2048))
    except Exception:
        st.error("This photo could not be opened. Please try a JPG or PNG.")
        st.stop()
    try:
        with st.spinner("Finding your panels and checking each one..."):
            jpeg = to_jpeg(photo)
            corners, pictures, (boxes, whole, whole_agree), panels = check_photo(jpeg, st.secrets["ROBOFLOW_API_KEY"])
    except Exception as error:
        st.error("The check did not work. Please try again in a minute.")
        st.caption(str(error)[:300] if isinstance(error, RuntimeError) else type(error).__name__)
        st.stop()

    st.subheader("1. The whole photo")
    left, right = st.columns(2)
    left.image(photo, caption="Your photo", width="stretch")
    right.image(draw_boxes(jpeg, boxes),
                caption=f"Whole photo: {WORDS[whole]}" + ("" if whole_agree else " (not sure, the models disagree)"), width="stretch")

    st.subheader("2. Your panels")
    if not corners:
        st.info("No separate panels were found. Try a photo that shows the edges of the panels clearly.")
        st.stop()
    st.image(draw_numbers(jpeg, corners, [final for _, final, _ in panels]), width="stretch")
    groups = {}
    for number, (_, final, _) in enumerate(panels, 1):
        groups.setdefault(final, []).append(str(number))
    problems = [f"- **{WORDS[name].capitalize()}:** panel {', '.join(groups[name])}" for name in ("Damage", "Bird-drop", "Dirt", "Snow") if name in groups]
    if problems:
        flagged = len(panels) - len(groups.get("Clean", []))
        st.warning(f"**Something was seen on {flagged} of {len(panels)} panels.** Look at the pictures below to check.\n" + "\n".join(problems))
    else:
        st.success(f"**Nothing was found on the {len(panels)} panels.** Very small marks can be missed.")
    st.caption("A few small marks do not always mean a panel needs cleaning. "
               "Panels at the edge of the photo may be cut off or left out.")

    st.subheader("3. Each panel, zoomed in")
    for start in range(0, len(panels), 3):
        for column, i in zip(st.columns(3), range(start, min(start + 3, len(panels)))):
            marks, final, agree = panels[i]
            column.image(draw_boxes(pictures[i], marks), width="stretch")
            column.markdown(f"**Panel {i + 1}: {WORDS[final]}**" + ("" if agree else " (not sure, the models disagree)"))

with st.expander("How it works"):
    st.write("An outlining AI (SAM 3) finds the panels. Our own code numbers them, cuts each one out and straightens it. "
             "Our detector and classifier check the whole photo, then every panel. "
             "AI models shrink photos before they look at them, so checking one panel at a time keeps small marks visible.")
    st.write("In our test on 102 of our own photos, it saw a problem on 144 of the 152 panels with bird droppings, "
             "and wrongly saw one on 17 of 332 clean panels. It did worse close up with strong shadows, "
             "and the panel finder missed some panels. We could not test dirt, damage or snow on our own single panels.")
    st.write("SolarSnap is a school science project. It can be wrong and does not replace an inspection by an installer.")
