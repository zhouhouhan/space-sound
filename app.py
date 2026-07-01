"""Space Sound Environment Simulator — Streamlit Main App.

Listen to the solar system — real NASA data transformed into sound.
中英双语支持 / Chinese-English bilingual support.
"""

import streamlit as st

from i18n import _, lang_button, toggle_lang
from ui.sound_library import render_sound_library
from ui.live_generator import render_live_generator
from ui.about_panel import render_about

st.set_page_config(
    page_title="Space Sound Simulator",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Init session state ──
if "lang" not in st.session_state:
    st.session_state.lang = "en"

# ── Dark theme ──
st.markdown(
    """
<style>
.stApp { background: #0a0a1a; color: #e0e0ff; }
.stTabs [data-baseweb="tab-list"] { gap: 2px; }
.stTabs [data-baseweb="tab"] { background: #1a1a3a; color: #a0a0ff; border-radius: 8px 8px 0 0; }
.stTabs [aria-selected="true"] { background: #2a2a5a; color: #ffffff; }
h1, h2, h3 { color: #c0c0ff; }
p { color: #c0c0e0; }
.language-btn { position: fixed; top: 12px; right: 12px; z-index: 999; }
[data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stDecoration"] { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)

# ── Language toggle ──
col_title, col_lang = st.columns([5, 1])
with col_title:
    st.title(_("app.title"))
    st.markdown(f"*{_('app.subtitle')}*")
with col_lang:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(lang_button(), use_container_width=True, type="secondary"):
        toggle_lang()
        st.rerun()

# ── Tabs ──
tab_labels = [_("tab.library"), _("tab.generator"), _("tab.about")]
tabs = st.tabs(tab_labels)

with tabs[0]:
    render_sound_library()

with tabs[1]:
    render_live_generator()

with tabs[2]:
    render_about()
