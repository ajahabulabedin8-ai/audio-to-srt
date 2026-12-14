

import streamlit as st
import tempfile
import os
from faster_whisper import WhisperModel

st.set_page_config(
    page_title="Audio to SRT Converter",
    page_icon="🎬"
)

st.title("🎬 Audio to SRT Converter")
st.write("অডিও আপলোড করুন এবং SRT সাবটাইটেল তৈরি করুন।")

audio = st.file_uploader(
    "Upload Audio",
    type=["mp3", "wav", "m4a", "ogg"]
)

language = st.selectbox(
    "Select Language",
    ["Auto Detect", "Bengali", "Hindi", "English"]
)

if audio and st.button("Generate SRT"):
    codes = {
        "Bengali": "bn",
        "Hindi": "hi",
        "English": "en"
    }

    path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(audio.name)[1]
        ) as f:
            f.write(audio.getvalue())
            path = f.name

        with st.spinner("Creating subtitles..."):
            model = WhisperModel(
                "small",
                device="cpu",
                compute_type="int8"
            )

            segments, info = model.transcribe(
                path,
                language=codes.get(language),
                vad_filter=True
            )

            def stamp(t):
                ms = round(t * 1000)
                h = ms // 3600000
                m = (ms % 3600000) // 60000
                s = (ms % 60000) // 1000
                ms %= 1000
                return f"{h:02}:{m:02}:{s:02},{ms:03}"

            result = []

            for i, seg in enumerate(segments, 1):
                result.append(
                    f"{i}\n"
                    f"{stamp(seg.start)} --> {stamp(seg.end)}\n"
                    f"{seg.text.strip()}\n"
                )

            srt = "\n".join(result)

        st.success("SRT তৈরি হয়েছে!")
        st.text_area("Subtitle Preview", srt, height=300)

        st.download_button(
            "Download SRT",
            srt.encode("utf-8-sig"),
            "subtitle.srt",
            "application/x-subrip"
        )

    except Exception as e:
        st.error(f"Error: {e}")

    finally:
        if path and os.path.exists(path):
            os.remove(path)
