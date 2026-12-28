# Whisper Studio

A multilingual speech-to-text workspace built with Faster-Whisper, Streamlit and TextBlob.

## Features

- Upload common audio formats or record a clip using the microphone.
- Transcribe speech in its original language or translate it to English.
- Review and edit transcripts, see segment timestamps, and export TXT, SRT or WebVTT.
- Inspect word counts, duration, language and English-language text sentiment.
- CPU-int8 Tiny Whisper model, cached between requests; temporary files are cleaned up on success and failure.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The first transcription downloads the multilingual model. No API key is necessary. Faster-Whisper uses PyAV for decoding rather than requiring the system FFmpeg executable. Use a recording up to 35 MB and eight minutes; results may contain recognition errors.

## Tests

```bash
python -m unittest discover -s tests -v
```

Offline tests simulate model output and validate temporary-file cleanup, subtitle formatting and input limits without downloading model weights.

## Deployment

Use Streamlit Community Cloud: choose this repository, branch `main`, and entry point `app.py`. The Tiny model is chosen for low CPU/memory use; the first run may be slow. The app sends uploaded audio to its host for processing. Use non-sensitive demonstration recordings on public deployments. The temporary file is deleted after processing; results remain in the active session.


### Vercel (browser version)

Import this repository into Vercel using the default branch and repository root. The included `vercel.json` serves only `web/` as a static application, without building Python or using a server-side function. The browser downloads pinned Transformers.js and the multilingual ONNX Whisper Tiny model on the first run. Audio stays local; the browser version supports upload/recording, transcription/English translation, timestamped subtitles and editable text. It does not include the Python version's language detection display or TextBlob sentiment analysis. Modern browser and internet access are required. Model downloads can be large, and CPU-based inference may be slow.

Local web preview: `python -m http.server 8000 --directory web` then open http://localhost:8000.

Web subtitle tests: `node web-tests/subtitles.test.mjs`.

## Author

Harshita Chaturvedi

