"""Audio processing helpers that can be tested without loading a speech model."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from math import isfinite

AUDIO_TYPES = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".webm"}
MAX_BYTES = 35 * 1024 * 1024
MAX_SECONDS = 8 * 60


@contextmanager
def temporary_audio(audio: bytes, filename: str):
    suffix = Path(filename).suffix.lower()
    if suffix not in AUDIO_TYPES or not audio:
        raise ValueError("Upload a non-empty supported audio file.")
    if len(audio) > MAX_BYTES:
        raise ValueError("Please choose a file under 35 MB.")
    path = None
    try:
        with NamedTemporaryFile(suffix=suffix, delete=False) as handle:
            path = Path(handle.name)
            handle.write(audio)
        yield path
    finally:
        if path is not None:
            path.unlink(missing_ok=True)


def transcribe_bytes(model, audio: bytes, filename: str):
    """Compatibility helper for models that return an immediate result."""
    with temporary_audio(audio, filename) as path:
        return model.transcribe(str(path))


def audio_duration(path):
    import av
    with av.open(str(path)) as container:
        audio_streams = container.streams.audio
        if not audio_streams:
            raise ValueError("The file has no audio stream.")
        stream = audio_streams[0]
        duration = (float(stream.duration * stream.time_base)
                    if stream.duration is not None and stream.time_base is not None
                    else float(container.duration / av.time_base) if container.duration is not None else None)
        if duration is None or not isfinite(duration) or duration <= 0:
            raise ValueError("Could not determine the audio duration. Try exporting the clip as WAV or MP3.")
        if duration > MAX_SECONDS:
            raise ValueError("Please use a recording no longer than eight minutes.")
        return duration


def transcribe_audio(model, audio, filename, language=None, translate=False,
                     progress=None, duration_reader=audio_duration):
    """Consume lazy model results before deleting the input file."""
    with temporary_audio(audio, filename) as path:
        duration = duration_reader(path)
        segments, info = model.transcribe(
            str(path), language=language, task="translate" if translate else "transcribe",
            beam_size=3, vad_filter=True, condition_on_previous_text=True,
        )
        rows = []
        for segment in segments:
            text = str(segment.text).strip()
            if not text:
                continue
            start = max(0.0, float(segment.start))
            end = max(start, float(segment.end))
            rows.append({"start": start, "end": end, "text": text})
            if progress:
                progress(min(1.0, end / duration))
        return {"segments": rows, "transcript": " ".join(r["text"] for r in rows),
                "language": getattr(info, "language", None), "output_language": "en" if translate else getattr(info, "language", None),
                "duration": duration, "translated": translate}


def format_timestamp(seconds, separator="."):
    millis = max(0, round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02}{separator}{millis:03}"


def subtitle_text(segments, vtt=False):
    sep = "." if vtt else ","
    blocks = []
    for i, row in enumerate(segments, 1):
        start = format_timestamp(row["start"], sep)
        end = format_timestamp(row["end"], sep)
        body = str(row["text"]).replace("-->", "→").strip()
        blocks.append(f"{'' if vtt else str(i) + chr(10)}{start} --> {end}\n{body}")
    return ("WEBVTT\n\n" if vtt else "") + "\n\n".join(blocks) + "\n"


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
