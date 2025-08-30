from flask import Flask, render_template, request, send_file, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
from PyPDF2 import PdfReader
import tempfile
import pathlib
import traceback

# Use pyttsx3 (offline) by default. If you prefer internet TTS, you can switch to gTTS in README.
try:
    import pyttsx3
except Exception:
    pyttsx3 = None

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'pdf'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.secret_key = 'change-this-in-production'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(path):
    text_chunks = []
    try:
        reader = PdfReader(path)
        for p in reader.pages:
            text = p.extract_text()
            if text:
                text_chunks.append(text)
    except Exception as e:
        raise e
    return '\n'.join(text_chunks)

def tts_save_offline(text, out_path):
    if pyttsx3 is None:
        raise RuntimeError('pyttsx3 is not installed. See README to install or use gTTS option.')
    engine = pyttsx3.init()
    # Optional: adjust voice/rate via engine properties here
    engine.setProperty('rate', 150)
    engine.save_to_file(text, out_path)
    engine.runAndWait()
    return out_path

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def convert():
    if 'pdf' not in request.files:
        flash('No file part')
        return redirect(request.url)
    file = request.files['pdf']
    if file.filename == '':
        flash('No selected file')
        return redirect(request.url)
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(save_path)
        try:
            text = extract_text_from_pdf(save_path)
            if not text.strip():
                flash('No extractable text found in PDF. Make sure the PDF contains selectable text (not scanned images).')
                return redirect(url_for('index'))
            # create output filename
            base_name = pathlib.Path(filename).stem
            out_audio = os.path.join(app.config['OUTPUT_FOLDER'], base_name + '.wav')
            # Attempt offline TTS first
            try:
                tts_save_offline(text, out_audio)
            except Exception as e:
                # fallback: write error and prompt user to use gTTS manually
                traceback.print_exc()
                flash('Offline TTS failed: ' + str(e) + '. See README for gTTS fallback.')
                return redirect(url_for('index'))
            return send_file(out_audio, as_attachment=True)
        except Exception as e:
            flash('Error processing PDF: ' + str(e))
            return redirect(url_for('index'))
    else:
        flash('Invalid file type. Upload a PDF.')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
