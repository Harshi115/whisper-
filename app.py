"""Whisper Studio — lightweight speech-to-text and subtitle workspace."""
import hashlib
import time

import streamlit as st
from faster_whisper import WhisperModel
from textblob import TextBlob
from audio_utils import MAX_BYTES, format_timestamp, sentiment_label, subtitle_text, transcribe_audio

st.set_page_config(page_title="Whisper Studio", page_icon="🎙️", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
.stApp{background:radial-gradient(ellipse at 85% -10%,#233c5a 0%,transparent 45%),#101826;}
.block-container{max-width:1200px;padding-top:2.4rem;padding-bottom:3rem}
.hero{border:1px solid #36516e;background:linear-gradient(125deg,#182e49,#213c4b 70%,#26334b);border-radius:24px;padding:30px 34px;margin-bottom:24px}
.hero h1{color:#eefaff;font-size:clamp(2rem,4.6vw,3.55rem);line-height:1.1;margin:8px 0 12px}
.hero p{font-size:1.03rem;color:#c3dbea;max-width:700px;margin-bottom:0}
.eyebrow{color:#6ee7e0;font-size:.8rem;font-weight:700;letter-spacing:.11em;text-transform:uppercase}
.wave{display:flex;align-items:center;gap:6px;height:50px;margin-top:18px}
.wave i{display:block;width:6px;border-radius:6px;height:var(--h);background:linear-gradient(#79f5db,#55a8ee)}
[data-testid="stVerticalBlockBorderWrapper"]{border-color:#324963!important}
[data-testid="stMetricValue"]{color:#7de7dc}
[data-testid="stTabs"] button{font-weight:650}
button[kind="primary"]{color:#101826!important;font-weight:750}
</style>
<div class="hero"><div class="eyebrow">Whisper Studio · Speech to text</div><h1>Turn speech into something useful.</h1>
<p>Transcribe recordings, translate speech into English, create timestamped subtitles and download your results.</p>
<div class="wave" aria-hidden="true">
<i style="--h:12px"></i><i style="--h:25px"></i><i style="--h:46px"></i><i style="--h:34px"></i><i style="--h:16px"></i><i style="--h:38px"></i><i style="--h:48px"></i><i style="--h:25px"></i><i style="--h:16px"></i><i style="--h:42px"></i><i style="--h:30px"></i><i style="--h:12px"></i>
</div></div>
""", unsafe_allow_html=True)

LANGUAGES = {"Auto detect": None, "English": "en", "Hindi": "hi", "French": "fr", "German": "de", "Spanish": "es", "Arabic": "ar", "Japanese": "ja", "Urdu": "ur", "Tamil": "ta", "Bengali": "bn", "Telugu": "te"}


@st.cache_resource(show_spinner=False, max_entries=1)
def load_model():
    # Tiny multilingual Whisper is practical on free CPU hosting. No secret API key.
    return WhisperModel("tiny", device="cpu", compute_type="int8", cpu_threads=2, num_workers=1)


with st.sidebar:
    st.header("About the workspace")
    st.write("Multilingual Whisper · CPU-optimized inference")
    st.caption("The first run downloads model weights. The lightweight model prioritizes fast previews; results may contain recognition errors.")
    st.markdown("[Source code](https://github.com/Harshi115/whisper-)")
    st.caption("Temporary audio files are removed after processing. Uploaded content is sent to the app server; use only non-sensitive recordings on public hosting.")

left, right = st.columns([1.05, 1.5], gap="large")
with left:
    with st.container(border=True):
        st.subheader("1 · Add audio")
        source = st.radio("Audio source", ["Upload a recording","Record microphone"], horizontal=True)
        if source == "Upload a recording":
            uploaded = st.file_uploader("Audio file", type=["mp3","wav","m4a","ogg","flac","webm"], help="Maximum 35 MB and eight minutes.")
        else:
            uploaded = st.audio_input("Record a short clip")
        if uploaded is not None:
            data = uploaded.getvalue()
            st.audio(data)
            st.caption(f"{len(data)/1024**2:.2f} MB · {uploaded.name}")
        else:
            data = None

        st.subheader("2 · Output settings")
        language = st.selectbox("Spoken language", list(LANGUAGES))
        output = st.radio("Task", ["Transcribe original language", "Translate to English"])
        translate = output == "Translate to English"
        st.caption("Public demo limit: 35 MB / 8 minutes. Use a short sample for fastest results.")
        start = st.button("Generate transcript", type="primary", use_container_width=True, disabled=data is None or len(data) > MAX_BYTES)
        if data is not None and len(data) > MAX_BYTES:
            st.warning("This file exceeds 35 MB.")
        if st.button("Clear results", use_container_width=True):
            st.session_state.pop("result", None)

    st.caption("No login or paid transcription API required.")

fingerprint = hashlib.sha256(data).hexdigest() if data else None
if st.session_state.get("audio_hash") != fingerprint:
    st.session_state.pop("result", None)
    st.session_state.audio_hash = fingerprint

with right:
    if start and data is not None:
        st.session_state.pop("result", None)
        try:
            with st.status("Preparing transcription…", expanded=True) as status:
                tick = time.monotonic()
                st.write("Loading the speech model (the first run can take longer).")
                model = load_model()
                bar = st.progress(0.0, text="Transcribing speech…")
                result = transcribe_audio(model, data, uploaded.name, LANGUAGES[language], translate,
                                          progress=lambda value: bar.progress(value, text="Transcribing speech…"))
                bar.progress(1.0, text="Finished")
                result["elapsed"] = time.monotonic() - tick
                st.session_state.result = result
                status.update(label="Transcription complete", state="complete", expanded=False)
        except ValueError as exc:
            st.warning(str(exc))
        except Exception:
            st.error("Unable to transcribe this clip. Try a shorter valid audio file, or retry after the model has loaded.")
    result = st.session_state.get("result")
    if result is None:
        with st.container(border=True):
            st.subheader("Your transcript")
            st.info("Upload or record a clip, choose your output, then select Generate transcript.")
            st.write("Your transcript, subtitles and speech analysis will appear here.")
    elif not result["transcript"]:
        st.info("No speech was detected in the recording. Try a clearer clip.")
    else:
        text = result["transcript"]
        segments = result["segments"]
        st.subheader("Your transcript")
        c1,c2,c3 = st.columns(3)
        c1.metric("Words", f"{len(text.split()):,}")
        c2.metric("Audio", f"{result['duration']/60:.1f} min")
        c3.metric("Language", (result["language"] or "Unknown").upper())
        st.caption(f"{'English translation' if result['translated'] else 'Original-language transcript'} · {result['elapsed']:.1f}s processing")
        transcript_tab, segments_tab, analysis_tab = st.tabs(["Transcript","Timestamps","Text analysis"])
        with transcript_tab:
            edited = st.text_area("Editable transcript", text, height=270, key=f"edit-{fingerprint}-{result['translated']}-{result['elapsed']}")
            st.download_button("Download transcript · TXT", edited, "transcript.txt", "text/plain", use_container_width=True)
            st.caption("Subtitles use the original timestamped model output, not manual edits.")
        with segments_tab:
            st.dataframe([{"Start":format_timestamp(row["start"]),"End":format_timestamp(row["end"]),"Text":row["text"]} for row in segments], use_container_width=True, hide_index=True)
            s1,s2=st.columns(2)
            s1.download_button("Download SRT",subtitle_text(segments),"subtitles.srt","application/x-subrip",use_container_width=True)
            s2.download_button("Download VTT",subtitle_text(segments,True),"subtitles.vtt","text/vtt",use_container_width=True)
        with analysis_tab:
            st.metric("Speech segments",len(segments))
            if result["output_language"] == "en":
                score=float(TextBlob(text).sentiment.polarity)
                st.metric("Text sentiment", sentiment_label(score), help=f"Polarity: {score:.2f} (−1 to +1)")
                st.progress((score+1)/2,text=f"Polarity {score:+.2f}")
                st.caption("This estimates English text polarity, not the speaker's emotional state.")
            else:
                st.info("Text sentiment is available for English output. Select Translate to English to use it with other languages.")
st.divider()
st.caption("Whisper Studio · Faster-Whisper, Streamlit and TextBlob · Temporary audio files are deleted after processing.")
