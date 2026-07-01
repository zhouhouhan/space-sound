"""About panel — science explanations and credits (bilingual)."""

import streamlit as st

from i18n import _


def render_about():
    st.header(_("about.header"))

    st.markdown(_("about.intro"))
    st.divider()

    # ── The Science ──
    st.subheader(_("about.science_title"))
    st.markdown(_("about.science_p1"))
    st.markdown(_("about.science_p2"))

    st.markdown(f"**{_('about.data_sources')}**")
    st.markdown(_("about.data_table"))

    st.markdown(f"**{_('about.techniques')}**")
    st.markdown(f"- {_('about.tech_param')}")
    st.markdown(f"- {_('about.tech_ambient')}")
    st.markdown(f"- {_('about.tech_future')}")

    st.divider()

    # ── Planet Table ──
    st.subheader(_("about.planet_table_title"))
    st.markdown(_("about.planet_table"))

    st.divider()

    # ── Tech & Credits ──
    st.subheader(_("about.tech_stack"))
    st.markdown("""
- **Data Access**: NASA CDAWeb HAPI protocol (no API key required)
- **Audio Engine**: NumPy, SciPy (custom synthesis, no ML models)
- **Audio Export**: SoundFile (WAV 16-bit PCM)
- **Visualization**: Matplotlib
- **Web App**: Streamlit
    """)

    st.markdown(f"**{_('about.refs')}**")
    st.markdown("""
- [NASA OMNI Dataset](https://omniweb.gsfc.nasa.gov/)
- [CDAWeb HAPI Server](https://cdaweb.gsfc.nasa.gov/hapi)
- [NASA Heliophysics](https://science.nasa.gov/heliophysics/)
    """)

    st.markdown(_("about.credits"))
