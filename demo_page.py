"""Exhibition demo (Experiment 12): a small model that only knows our hobby panel.

Take a photo of the panel, with or without white patches on it, and the model names what it sees.
"""
import streamlit as st

import words as w
from models import ask_one
from photos import ask_for_photo, check_kept_photo, forget, keep_photo

DEMO_MODEL = "solarsnap/demo-set-1-convnext_tiny-t1"
SURE = 0.70  # below this the page says "Not sure". Chosen before the model was trained.


@st.cache_data(show_spinner=False, max_entries=50)
def ask_demo(jpeg, _key):
    """One photo in; out come the photo, the answer and how sure the model is."""
    reply = ask_one(DEMO_MODEL, jpeg, _key)
    if "top" not in reply:
        raise RuntimeError("The demo model did not give an answer.")
    return jpeg, reply["top"], float(reply["confidence"])


st.title(w.DEMO_TITLE)
st.write(w.DEMO_INTRO)
st.caption(w.DEMO_NOTE)

if "demo_photo" in st.session_state:
    check_kept_photo("demo", w.DEMO_BUSY, lambda jpeg: ask_demo(jpeg, st.secrets["ROBOFLOW_API_KEY"]))
elif "demo_result" not in st.session_state:
    if st.radio(w.DEMO_HOW_PHOTO, [w.DEMO_PHONE, w.DEMO_WEBCAM], horizontal=True) == w.DEMO_PHONE:
        ask_for_photo("demo", w.DEMO_SNAP)
    else:
        file = st.camera_input(w.DEMO_SNAP)
        if file:
            keep_photo("demo", file)
else:
    jpeg, top, sure = st.session_state["demo_result"]
    name = top.strip().lower().replace("-", " ").replace("_", " ")
    if sure < SURE:
        st.info(w.DEMO_UNSURE.format(name=name, sure=f"{sure:.0%}"))
    elif name == "clean":
        st.success(w.DEMO_CLEAN.format(sure=f"{sure:.0%}"))
    else:
        st.warning(w.DEMO_DROPPINGS.format(sure=f"{sure:.0%}"))
    st.button(w.DEMO_AGAIN, on_click=forget, args=("demo",), type="primary")
    st.image(jpeg, width=300)
