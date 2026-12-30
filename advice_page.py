"""Advice page: five questions, then fixed rules (no AI) say whether the panels need an inspection or a clean."""
import streamlit as st

import words as w

QUESTIONS = {"installed": (w.ASK_INSTALLED, w.INSTALLED), "inspected": (w.ASK_INSPECTED, w.INSPECTED),
             "output": (w.ASK_OUTPUT, w.OUTPUT), "signs": (w.ASK_SIGNS, w.SIGNS), "dirt": (w.ASK_DIRT, w.DIRT)}

DAMAGE = {"DAMAGE_LIKELY", "DAMAGE_UNSURE"}                    # advice names from cleaning.py
CLEANING = {"CLEAN_NOW", "CLEAN_LATER", "CLEAN_RECHECK"}


def inspection(a, photo):
    """The first rule that fits wins, so the most urgent ones come first. Answers count from 0 in the lists in words.py."""
    if a["signs"] == 1:
        return st.error, w.INSPECT_NOW
    if a["output"] == 1:
        return st.warning, w.INSPECT_OUTPUT
    if photo & DAMAGE:
        return st.warning, w.INSPECT_PHOTO
    if a["inspected"] == 0:                             # in the last 2 years
        return st.success, w.INSPECT_OK
    if a["inspected"] == 1:                             # 2 to 5 years ago
        return st.info, w.INSPECT_SOON
    if a["inspected"] == 3 and a["installed"] == 0:     # never, but the panels are new
        return st.info, w.INSPECT_FIRST
    if a["inspected"] == 4:                             # doesn't know
        return st.info, w.INSPECT_FIND_OUT
    return st.warning, w.INSPECT_BOOK                   # never, or more than 5 years ago


st.title(w.ADVICE_TITLE)
st.write(w.ADVICE_INTRO)
st.info(w.ADVICE_SURVEY)

# The answers are kept in session_state, so they are still here after a visit to another page.
saved = st.session_state.get("advice_answers", {})
with st.form("questions"):
    answers = {name: st.radio(question, range(len(options)), index=saved.get(name),
                              format_func=options.__getitem__, key=f"ask_{name}")
               for name, (question, options) in QUESTIONS.items()}
    if st.form_submit_button(w.ADVICE_BUTTON, type="primary"):
        st.session_state["advice_answers"] = saved = answers

if saved and None in saved.values():
    st.warning(w.ADVICE_MISSING)
elif saved:
    result = st.session_state.get("main_result")
    photo = {name for name, _ in result[3]} if result else set()

    show, text = inspection(saved, photo)
    show(text)
    if text not in (w.INSPECT_NOW, w.INSPECT_PHOTO):  # damage needs an installer now, not a timetable
        st.info(w.INSPECT_TIMING)
    if saved["dirt"] == 1:
        st.warning(w.WASH_YES)
    elif saved["dirt"] == 2 and not result:
        st.info(w.WASH_UNSURE)
    elif saved["dirt"] == 0 and not photo & CLEANING:
        st.success(w.WASH_NO)

    if not result:
        st.write(w.PHOTO_NONE)
    else:
        st.write(w.PHOTO_DAMAGE if photo & DAMAGE else w.PHOTO_CLEAR)
        if photo & CLEANING:
            st.write(w.PHOTO_CLEAN)
    if saved["output"] == 2:
        st.write(w.OUTPUT_TIP)
    if saved["signs"] == 2:
        st.write(w.SIGNS_TIP)
    st.page_link("main_page.py", label=w.MAIN_LINK, icon="☀️")

with st.expander(w.HOW_TITLE):
    st.write(w.ADVICE_HOW)
    st.write(w.DISCLAIMER)

if saved and None not in saved.values():
    st.caption(w.INSTALLERS_NOTE)
