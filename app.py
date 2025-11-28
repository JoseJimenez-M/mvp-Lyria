import streamlit as st
import asyncio
import os
import time
from lyria_generator import generate_music_file
import audio_utils

st.set_page_config(page_title="Athena Audio Studio", layout="wide", page_icon="🎹")

st.markdown("""
<style>
    .stButton>button { width: 100%; border-radius: 5px; }
    .stProgress > div > div > div > div { background-color: #4CAF50; }
    .big-font { font-size:20px !important; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

if 'view_mode' not in st.session_state:
    st.session_state.view_mode = 'simple'
if 'original_file' not in st.session_state:
    st.session_state.original_file = None
if 'working_file' not in st.session_state:
    st.session_state.working_file = None
if 'segments_info' not in st.session_state:
    st.session_state.segments_info = []
if 'last_generated_segment' not in st.session_state:
    st.session_state.last_generated_segment = None


def switch_to_advanced():
    if st.session_state.original_file and os.path.exists(st.session_state.original_file):
        st.session_state.working_file = audio_utils.create_working_copy(st.session_state.original_file)
        st.session_state.view_mode = 'advanced'
        st.rerun()


def exit_advanced(save=False):
    import gc
    gc.collect()

    if save and st.session_state.working_file:
        import shutil

        base_name = os.path.splitext(st.session_state.original_file)[0]
        clean_name = base_name.split('_edited')[0]
        new_filename = f"{clean_name}_edited_{int(time.time())}.wav"

        shutil.copy(st.session_state.working_file, new_filename)

        old_file = st.session_state.original_file

        st.session_state.original_file = new_filename

        if old_file and os.path.exists(old_file):
            try:
                os.remove(old_file)
            except PermissionError:
                print(f"No se pudo borrar el original viejo: {old_file} (Bloqueado)")
                pass

        st.success(f"Edit saved! Replaced previous version.")


    if st.session_state.working_file and os.path.exists(st.session_state.working_file):
        try:
            os.remove(st.session_state.working_file)
        except PermissionError:
            time.sleep(0.5)
            try:
                os.remove(st.session_state.working_file)
            except:
                pass

    for filename in os.listdir():
        if filename.startswith("candidate_seg_") and filename.endswith(".wav"):
            try:
                os.remove(filename)
            except:
                pass

    st.session_state.view_mode = 'simple'
    st.session_state.working_file = None
    st.session_state.segments_info = []
    st.session_state.last_generated_segment = None




# =================================
#  CHAT MODE
# ==========================
if st.session_state.view_mode == 'simple':
    st.title("Athena Audio Gen")
    st.caption("Generate base tracks using Lyria Realtime")

    col1, col2 = st.columns([2, 1])

    with col1:
        prompt = st.text_area("Prompt", "A lo-fi beat with jazz piano, relaxing atmosphere", height=100)

        c1, c2, c3 = st.columns(3)
        duration = c1.slider("Duration (s)", 5, 60, 20)
        bpm = c2.slider("BPM", 60, 180, 90)
        density = c3.slider("Density", 0.0, 1.0, 0.5)

        if st.button("Generate Audio", type="primary"):
            with st.spinner("Calling Lyria API..."):
                filename = f"track_{int(time.time())}.wav"
                result = asyncio.run(generate_music_file(prompt, duration, bpm, 7.0, density, filename))

                if result:
                    st.session_state.original_file = result
                    st.session_state.original_prompt = prompt
                    st.success("Audio Generated!")

    with col2:
        if st.session_state.original_file:
            st.markdown("### Result")
            st.audio(st.session_state.original_file)

            st.markdown("---")
            st.info("Want to edit specific parts?")
            if st.button("⚙️ Advanced Settings"):
                switch_to_advanced()

# ======================
#  ADVANCED EDITOR
# =======================
elif st.session_state.view_mode == 'advanced':
    st.title("Studio Editor")

    st.markdown("#### Main Track (Working Copy)")
    st.audio(st.session_state.working_file)

    total_duration = audio_utils.get_audio_duration(st.session_state.working_file)

    st.markdown("---")

    c_seg1, c_seg2 = st.columns([1, 3])
    with c_seg1:
        st.markdown("**Segmentation Strategy**")
        num_segments = st.number_input("Number of Segments", min_value=1, max_value=10, value=4)
        if st.button("Apply Segmentation"):
            seg_len = total_duration / num_segments
            st.session_state.segments_info = []
            for i in range(num_segments):
                st.session_state.segments_info.append({
                    "id": i + 1,
                    "start": round(i * seg_len, 2),
                    "end": round((i + 1) * seg_len, 2),
                    "name": f"Segment {i + 1}"
                })
            st.success(f"Track divided into {num_segments} parts.")

    with c_seg2:
        if st.session_state.segments_info:
            st.markdown("**Timeline Visualization**")
            cols = st.columns(len(st.session_state.segments_info))
            for idx, seg in enumerate(st.session_state.segments_info):
                cols[idx].info(f"**{seg['name']}**\n\n{seg['start']}s - {seg['end']}s")

    st.markdown("---")

    if st.session_state.segments_info:
        st.markdown("### 🛠️ Modify Segment")

        seg_options = [s['name'] for s in st.session_state.segments_info]
        selected_seg_name = st.selectbox("Select Segment to Edit", seg_options)

        selected_seg = next(s for s in st.session_state.segments_info if s['name'] == selected_seg_name)

        col_edit_L, col_edit_R = st.columns([2, 1])

        with col_edit_L:
            st.write(f"Editing: **{selected_seg_name}** ({selected_seg['start']}s to {selected_seg['end']}s)")

            default_prompt_text = st.session_state.get('original_prompt', "")

            new_prompt = st.text_area(
                "New Prompt for this section:",
                value=default_prompt_text, 
                height=80
            )
            ec1, ec2, ec3 = st.columns(3)
            new_bpm = ec1.slider("BPM", 60, 180, 90, key="nbpm")
            new_density = ec2.slider("Density", 0.0, 1.0, 0.6, key="ndens")
            crossfade_val = ec3.number_input("Crossfade (s)", 1, 10, 5)

            if st.button(f"⚡ Re-Generate {selected_seg_name}"):
                duration_needed = selected_seg['end'] - selected_seg['start']
                gen_duration = duration_needed + (crossfade_val / 2)

                with st.spinner(f"Generating candidate for {selected_seg_name}..."):
                    cand_filename = f"candidate_seg_{selected_seg['id']}.wav"
                    res = asyncio.run(generate_music_file(
                        new_prompt, int(gen_duration), new_bpm, 7.0, new_density, cand_filename
                    ))
                    if res:
                        st.session_state.last_generated_segment = res
                        st.success("Candidate segment generated!")

        with col_edit_R:
            st.markdown("**Preview Candidate**")
            if st.session_state.last_generated_segment:
                st.audio(st.session_state.last_generated_segment)

                if st.button("Replace Segment", type="primary"):
                    with st.spinner("Stitching audio..."):
                        new_work_file = audio_utils.stitch_segment_into_track(
                            st.session_state.working_file,
                            st.session_state.last_generated_segment,
                            selected_seg['start'],
                            selected_seg['end'],
                            crossfade_ms=crossfade_val * 1000
                        )
                        st.session_state.working_file = new_work_file
                        st.session_state.last_generated_segment = None  # Reset
                        st.success("Segment replaced! Listen to the Main Track above.")
                        time.sleep(1)
                        st.rerun()
            else:
                st.info("Generate a segment first to see options.")

    st.markdown("---")

    fc1, fc2, fc3 = st.columns([1, 4, 1])

    fc1.button(
        "Cancel",
        on_click=exit_advanced,
        args=(False,)
    )

    fc3.button(
        "DONE",
        type="primary",
        on_click=exit_advanced,
        args=(True,)
    )