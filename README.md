# Whisper Audio Transcription & Sentiment Analysis

A Streamlit app that transcribes uploaded speech using Whisper and estimates English-language text sentiment with TextBlob.

## Features

- Upload MP3, WAV, M4A or OGG audio, preview it and start transcription explicitly.
- Download the resulting transcript as a text file.
- Display the detected language; show English-language sentiment only when appropriate.
- Reuse the loaded model between interactions and remove temporary audio files after success or failure.

## Getting started

Install Python and FFmpeg (ensure `ffmpeg` is on your PATH), then run:

```bash
python -m venv .venv
# Activate: source .venv/bin/activate (macOS/Linux) or .venv\Scripts\activate (Windows)
pip install -r requirements.txt
streamlit run app.py
```

The base Whisper model downloads on first use. This repository is a local prototype, not a hosted transcription service. Audio is processed in the running app environment; avoid sending sensitive audio to a public deployment. TextBlob sentiment is a rough text polarity estimate, not an emotion classifier.

## Offline helper tests

```bash
python -m unittest discover -s tests -v
```

These tests validate temporary-file cleanup on success and failure, audio validation and sentiment thresholds without downloading the model.

## Author

Harshita Chaturvedi
