"""
JanSetu (जनसेतु) — National Civic Services & Resolution Portal
Cross-Departmental Municipal Grievance & Service Request Tracking
Non-Syllabus Project (NSP) • Government of Rajasthan Urban Local Bodies

Powered by JanSetu Clean UI Architecture (Tailwind CSS + Lucide Icons)
"""

import streamlit as st
import streamlit.components.v1 as components
import os

# ════════════════════════════════════════════════════════════════════════════
# STREAMLIT FULL-BLEED APP CONTAINER
# ════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="JanSetu — One Civic App",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Remove Streamlit container chrome, margins, and toolbars
st.markdown("""
<style>
    #MainMenu {visibility: hidden; display: none !important;}
    header {visibility: hidden; display: none !important;}
    footer {visibility: hidden; display: none !important;}
    [data-testid="stToolbar"] {visibility: hidden; display: none !important;}
    [data-testid="stDecoration"] {visibility: hidden; display: none !important;}
    [data-testid="stHeader"] {display: none !important;}
    
    .stApp {
        background-color: #0c1527 !important;
    }
    
    [data-testid="stMainBlockContainer"],
    [data-testid="stAppViewBlockContainer"],
    [data-testid="stVerticalBlock"],
    .element-container,
    .stCustomComponentV1,
    .block-container {
        padding-top: 0rem !important;
        padding-bottom: 0rem !important;
        padding-left: 0rem !important;
        padding-right: 0rem !important;
        margin: 0rem !important;
        max-width: 100% !important;
    }
    
    iframe {
        width: 100% !important;
        height: 100vh !important;
        border: none !important;
        display: block !important;
        overflow: hidden !important;
    }
</style>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# RENDER JANSETU UI TEMPLATE
# ════════════════════════════════════════════════════════════════════════════

HTML_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")

if os.path.exists(HTML_FILE):
    with open(HTML_FILE, "r", encoding="utf-8") as f:
        html_markup = f.read()
    components.html(html_markup, height=640, scrolling=False)
else:
    st.error("index.html not found in project directory.")
