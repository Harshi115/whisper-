import hashlib
import streamlit as st
import whisper
from textblob import TextBlob
from audio_utils import transcribe_bytes, sentiment_label

st.set_page_config(page_title="Audio Transcription", page_icon="🎙", layout="centered")
st.title("🎙 Audio Transcription & Sentiment")
st.write("Upload speech to transcribe it and explore English-language text sentiment.")
st.caption("Audio is processed by the running app. Model files are downloaded on first use; avoid uploading sensitive recordings to public deployments.")


@st.cache_resource(show_spinner=False)
def load_model():
    return whisper.load_model("base")


uploaded = st.file_uploader("Upload audio", type=["mp3", "wav", "m4a", "ogg"])
if uploaded:
    data = uploaded.getvalue()
    fingerprint = hashlib.sha256(data).hexdigest()
    st.audio(data)
    if st.session_state.get("audio_hash") != fingerprint:
        st.session_state.pop("transcription", None)
        st.session_state.audio_hash = fingerprint
    if st.button("Transcribe audio", type="primary", use_container_width=True):
        st.session_state.pop("transcription", None)
        try:
            with st.spinner("Loading the model and transcribing audio…"):
                model = load_model()
                st.session_state.transcription = transcribe_bytes(model, data, uploaded.name)
        except Exception:
            st.error("Transcription failed. Check that the file is valid, FFmpeg is installed and the model can be loaded.")
    result = st.session_state.get("transcription")
    if result is not None:
        transcript = str(result.get("text", "")).strip()
        language = result.get("language")
        if not transcript:
            st.info("No speech was detected.")
        else:
            st.success("Transcription complete")
            if language:
                st.caption(f"Detected language: {language}")
            st.subheader("Transcript")
            st.write(transcript)
            st.download_button("Download transcript",transcript,"transcript.txt","text/plain",use_container_width=True)
            st.subheader("Text sentiment")
            if language == "en":
                score = float(TextBlob(transcript).sentiment.polarity)
                st.metric(sentiment_label(score), f"{score:.2f}", help="TextBlob polarity ranges from -1 to +1.")
                st.caption("Text sentiment is a rough estimate, not a measure of the speaker’s emotions.")
            else:
                st.info("Sentiment is only displayed for English transcripts because this analyzer is English-based.")
else:
    st.session_state.pop("audio_hash", None)
    st.session_state.pop("transcription", None)
