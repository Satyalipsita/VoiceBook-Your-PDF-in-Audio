# PDF → Audiobook (Flask)

## What this is
A simple Flask web app that accepts a PDF upload, extracts selectable text using PyPDF2, and converts the text to audio using **pyttsx3** (offline TTS). The app returns an audio file for download.

## Files
- `app.py` — Flask application (main)
- `requirements.txt` — Python dependencies
- `templates/index.html` — Upload form
- `uploads/` — temporary uploads (created at runtime)
- `outputs/` — generated audio files (created at runtime)

## Install & Run (recommended in a virtualenv)

```bash
python -m venv venv
source venv/bin/activate       # macOS / Linux
venv\Scripts\activate        # Windows (PowerShell)
pip install -r requirements.txt
python app.py
```

The app runs on http://127.0.0.1:5000 by default.

## Notes & Troubleshooting
- If `pyttsx3` fails or you prefer an alternative, you can use **gTTS** (Google TTS) as a fallback — this requires internet. Example snippet:

```python
from gtts import gTTS
tts = gTTS(text=the_text, lang='en')
tts.save('output.mp3')
```

- For scanned/image-only PDFs, use OCR (Tesseract) first. Example pipeline: `tesseract` -> text -> TTS.
- On some platforms `pyttsx3` voices or drivers may require additional system packages (like `espeak` on Linux or SAPI on Windows).

## License
MIT
