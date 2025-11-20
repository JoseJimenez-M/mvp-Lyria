# app.py

import streamlit as st
import asyncio
import os
from lyria_generator import generate_music_file

st.set_page_config(
    page_title="Lyria MVP",
    page_icon="🎶",
    layout="wide"
)

st.title("Lyria MVP 🎵 (WebSocket API)")
st.caption("A prototype using the low-level WebSocket API for generation.")

st.markdown("---")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Generation Controls")

    user_prompt = st.text_area(
        "Prompt:",
        "A slow, melancholic rock electric guitar riff, with soft drums.",
        height=100
    )

    c1, c2, c3 = st.columns(3)
    duration = c1.slider("Duration (s)", 5, 30, 10)
    bpm = c2.slider("BPM", 60, 180, 120)
    guidance = c3.slider("Guidance", 0.0, 20.0, 7.0, 0.5)

    density = st.slider("Density (Musical Notes)", 0.0, 1.0, 0.5, 0.1)

    st.markdown("---")

    if st.button("Generate Music", type="primary"):
        if not user_prompt:
            st.error("Please enter a prompt to generate music.")
        elif "GOOGLE_API_KEY" not in os.environ:
            st.error("GOOGLE_API_KEY environment variable not set.")
        else:
            with st.spinner(f"Generating {duration}s of music... This will block until complete."):
                try:

                    audio_path = asyncio.run(generate_music_file(
                        prompt=user_prompt,
                        duration_seconds=duration,
                        bpm=bpm,
                        guidance=guidance,
                        density=density
                    ))

                    if audio_path and os.path.exists(audio_path):
                        st.success("Music generated successfully!")

                        audio_file = open(audio_path, 'rb')
                        audio_bytes = audio_file.read()
                        st.audio(audio_bytes, format='audio/wav')
                    else:
                        st.error("Failed to generate or find the audio file.")

                except Exception as e:
                    st.error(f"An error occurred: {e}")

with col2:
    st.info(
        """
        **What is this?**
        This MVP uses the **low-level WebSocket API** to demonstrate "Text-to-Music" capabilities.

        **Goal:**
        Evaluate the model's performance and control
        for a potential **Athena** integration.
        """
    )