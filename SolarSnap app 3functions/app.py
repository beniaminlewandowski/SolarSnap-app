"""SolarSnap website: this file makes the menu and the links at the top. Each page has its own file."""
import base64

import streamlit as st

import words as w

# the menu button: three dots, each with a line to its right
ICON = base64.b64encode(b'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="white">
<circle cx="4" cy="5" r="2"/><rect x="8" y="3.6" width="14" height="2.8" rx="1.4"/>
<circle cx="4" cy="12" r="2"/><rect x="8" y="10.6" width="14" height="2.8" rx="1.4"/>
<circle cx="4" cy="19" r="2"/><rect x="8" y="17.6" width="14" height="2.8" rx="1.4"/></svg>''').decode()

st.set_page_config(page_title="SolarSnap", page_icon="☀️")
# the page is a little wider than normal, so two photos fit side by side
st.markdown("""<style>
[data-testid=stMainBlockContainer] {max-width: 1100px}
[data-testid=stExpandSidebarButton] {width: 56px; height: 56px; border-radius: 12px;
    background: #C2410C url(data:image/svg+xml;base64,%s) center / 34px no-repeat !important}
[data-testid=stExpandSidebarButton] * {visibility: hidden}
</style>""" % ICON, unsafe_allow_html=True)

main = st.Page("main_page.py", title=w.MENU_MAIN, icon="☀️", default=True)
advice = st.Page("advice_page.py", title=w.MENU_ADVICE, icon="📋", url_path="Advice")
# the printed QR code opens /Live_demo, so never change this url_path
demo = st.Page("demo_page.py", title=w.MENU_DEMO, icon="🎪", url_path="Live_demo")

page = st.navigation([main, advice, demo])
with st.container(horizontal=True):  # links to the two pages that aren't open now
    for other, label in ((main, w.LINK_MAIN), (advice, w.LINK_ADVICE), (demo, w.LINK_DEMO)):
        if other.url_path != page.url_path:
            st.page_link(other, label=label, icon=other.icon, width="content")
page.run()
