"""Sound Library UI — browse, play, and download celestial body sounds."""

import streamlit as st

from i18n import _
from sonification.mix import audio_to_wav_bytes
from planets.catalog import get_body_display_list, generate_body_sound


@st.cache_data
def generate_cached_sound(body_name: str, duration_sec: int = 30) -> bytes:
    """Generate and cache WAV bytes for a body sound."""
    audio = generate_body_sound(body_name, duration_sec=duration_sec)
    return audio_to_wav_bytes(audio, 22050)


def render_sound_library():
    st.header(_("lib.header"))
    st.markdown(_("lib.subtitle"))

    bodies = get_body_display_list()

    if "sound_cache_loaded" not in st.session_state:
        st.session_state.sound_cache_loaded = False

    if not st.session_state.sound_cache_loaded:
        progress_bar = st.progress(0, text=_("lib.generating"))
        for i, body in enumerate(bodies):
            generate_cached_sound(body["name"])
            progress_bar.progress(
                (i + 1) / len(bodies),
                text=_("lib.generating_n", emoji=body["emoji"], name=body["name"]),
            )
        st.session_state.sound_cache_loaded = True
        progress_bar.empty()

    cols = st.columns(3)
    for idx, body in enumerate(bodies):
        with cols[idx % 3]:
            with st.container(border=True):
                st.subheader(f"{body['emoji']} {body['name']}")
                st.caption(body["description"])
                wav_bytes = generate_cached_sound(body["name"])
                st.audio(wav_bytes, format="audio/wav")
                st.download_button(
                    label=_("lib.download"),
                    data=wav_bytes,
                    file_name=f"space_{body['name'].lower()}.wav",
                    mime="audio/wav",
                    key=f"dl_{body['name']}",
                )

    st.divider()
    if st.button(_("lib.regenerate")):
        st.cache_data.clear()
        st.session_state.sound_cache_loaded = False
        st.rerun()
