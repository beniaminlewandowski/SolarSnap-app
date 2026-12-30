"""Exhibition demo (Experiment 12): a small model that only knows our hobby panel.

Take a photo of the panel, with or without white patches on it, and the model names what it sees.
"""
import streamlit as st

import words as w
from models import ask_one
from photos import open_photo, show_failure

DEMO_MODEL = "solarsnap/demo-set-1-convnext_tiny-t1"
SURE = 0.70  # below this the page says "Not sure". Chosen before the model was trained.


@st.cache_data(show_spinner=False, max_entries=50)
def ask_demo(jpeg, _key):
    reply = ask_one(DEMO_MODEL, jpeg, _key)
    if "top" not in reply:
        raise RuntimeError("The demo model did not give an answer.")
    return reply["top"], float(reply["confidence"])


def clear():
    st.session_state.pop("demo_result", None)
    st.session_state["demo_turn"] = st.session_state.get("demo_turn", 0) + 1  # a new number empties the photo box


st.title(w.DEMO_TITLE)
st.write(w.DEMO_INTRO)
st.caption(w.DEMO_NOTE)

# The result is kept in session_state, so it is still here after a visit to another page.
if "demo_result" not in st.session_state:
    turn = st.session_state.get("demo_turn", 0)
    if st.radio(w.DEMO_HOW_PHOTO, [w.DEMO_PHONE, w.DEMO_WEBCAM], horizontal=True) == w.DEMO_PHONE:
        # no list of file types here: with one, some Android phones hide the camera and only show the gallery
        file = st.file_uploader(w.DEMO_UPLOAD, key=f"demo_photo{turn}")
    else:
        file = st.camera_input(w.DEMO_SNAP, key=f"demo_webcam{turn}")
    if file:
        jpeg = open_photo(file)
        try:
            with st.spinner(w.DEMO_BUSY):
                top, sure = ask_demo(jpeg, st.secrets["ROBOFLOW_API_KEY"])
        except Exception as error:
            show_failure(error)
        st.session_state["demo_result"] = (jpeg, top, sure)
        st.rerun()
else:
    jpeg, top, sure = st.session_state["demo_result"]
    name = top.strip().lower().replace("-", " ").replace("_", " ")
    if sure < SURE:
        st.info(w.DEMO_UNSURE.format(name=name, sure=f"{sure:.0%}"))
    elif name == "clean":
        st.success(w.DEMO_CLEAN.format(sure=f"{sure:.0%}"))
    else:
        st.warning(w.DEMO_DROPPINGS.format(sure=f"{sure:.0%}"))
    st.button(w.DEMO_AGAIN, on_click=clear, type="primary")
    st.image(jpeg, width=300)
