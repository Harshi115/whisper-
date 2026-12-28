"""Small, independently testable helpers for uploaded audio."""
from pathlib import Path
from tempfile import NamedTemporaryFile

AUDIO_TYPES = {".mp3", ".wav", ".m4a", ".ogg"}


def transcribe_bytes(model, audio: bytes, filename: str):
    """Pass a temporary audio file to the model and delete it on every path."""
    extension = Path(filename).suffix.lower()
    if extension not in AUDIO_TYPES or not audio:
        raise ValueError("Upload a non-empty supported audio file.")
    path = None
    try:
        with NamedTemporaryFile(suffix=extension, delete=False) as handle:
            path = Path(handle.name)
            handle.write(audio)
        return model.transcribe(str(path))
    finally:
        if path is not None:
            path.unlink(missing_ok=True)


def sentiment_label(score: float) -> str:
    if score > .5:
        return "Highly positive"
    if score > 0:
        return "Slightly positive"
    if score < -.5:
        return "Highly negative"
    if score < 0:
        return "Slightly negative"
    return "Neutral"
