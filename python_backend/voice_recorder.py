import os
import sys
import json
import subprocess
import tempfile
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import whisper
import torch

app = Flask(__name__)
CORS(app)

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "..", "audio_files")
MODEL_SIZE = "base"  # "tiny", "base", "small", "medium", "large"

LANGUAGE_CODES = {
    "hi": "Hindi",
    "mr": "Marathi", 
    "ta": "Tamil",
    "te": "Telugu",
    "gu": "Gujarati",
    "bn": "Bengali",
    "kn": "Kannada",
    "ml": "Malayalam",
    "en": "English"
}

# Ensure audio directory exists
os.makedirs(AUDIO_DIR, exist_ok=True)

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def convert_audio(input_path, output_path):
    """Convert audio to WAV format"""
    command = [
        'ffmpeg', '-i', input_path,
        '-ar', '16000',  # Sample rate
        '-ac', '1',      # Mono channel
        '-c:a', 'pcm_s16le',
        output_path,
        '-y'
    ]
    subprocess.run(command, capture_output=True)

# ========== ADD THIS ROUTE ==========
@app.route('/')
def index():
    """Default route - shows server info"""
    return jsonify({
        "server": "Python Voice Transcription Server",
        "version": "1.0",
        "status": "running",
        "model": MODEL_SIZE,
        "endpoints": {
            "GET /": "Server information",
            "GET /health": "Health check",
            "POST /transcribe": "Transcribe audio (multipart/form-data with 'audio' file and 'language' parameter)"
        },
        "supported_languages": LANGUAGE_CODES,
        "audio_directory": AUDIO_DIR
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    has_ffmpeg = check_ffmpeg()
    has_torch = torch.cuda.is_available() if torch.cuda.is_available() else "CPU"
    
    return jsonify({
        "status": "ok",
        "ffmpeg_available": has_ffmpeg,
        "device": has_torch,
        "model": MODEL_SIZE,
        "languages": list(LANGUAGE_CODES.keys()),
        "port": 5001,
        "server_time": datetime.now().isoformat()
    })

@app.route('/transcribe', methods=['POST'])
def transcribe_audio():
    """Transcribe audio file"""
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided"}), 400
    
    audio_file = request.files['audio']
    language = request.form.get('language', 'hi')
    
    # Validate language
    if language not in LANGUAGE_CODES:
        return jsonify({
            "error": f"Unsupported language: {language}",
            "supported_languages": list(LANGUAGE_CODES.keys())
        }), 400
    
    # Save uploaded file
    temp_input = tempfile.NamedTemporaryFile(delete=False, suffix='.webm')
    audio_file.save(temp_input.name)
    temp_input.close()
    
    # Convert to WAV
    temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
    temp_wav.close()
    
    try:
        print(f"Converting audio from {temp_input.name} to {temp_wav.name}")
        convert_audio(temp_input.name, temp_wav.name)
        
        # Load Whisper model (first time will download)
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading whisper-{MODEL_SIZE} model on {device}...")
        model = whisper.load_model(MODEL_SIZE, device=device)
        print("Model loaded successfully!")
        
        # Transcribe
        print(f"Transcribing audio in language: {language}")
        result = model.transcribe(
            temp_wav.name,
            language=language if language != 'en' else None,
            task="transcribe"
        )
        
        transcription = result['text']
        
        # Clean up temp files
        os.unlink(temp_input.name)
        os.unlink(temp_wav.name)
        
        print(f"Transcription successful! Length: {len(transcription)} characters")
        
        return jsonify({
            "success": True,
            "transcription": transcription,
            "language": LANGUAGE_CODES.get(language, "Unknown"),
            "language_code": language,
            "model": MODEL_SIZE,
            "text_length": len(transcription),
            "processing_time": "completed"
        })
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(temp_input.name):
            os.unlink(temp_input.name)
        if os.path.exists(temp_wav.name):
            os.unlink(temp_wav.name)
        
        print(f"Transcription error: {str(e)}")
        
        return jsonify({
            "error": str(e),
            "success": False,
            "supported_languages": list(LANGUAGE_CODES.keys())
        }), 500

# ========== ADD THIS TEST ENDPOINT ==========
@app.route('/test', methods=['GET'])
def test_endpoint():
    """Test endpoint to verify server is working"""
    return jsonify({
        "message": "Server is working!",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            {"method": "GET", "path": "/", "description": "Server information"},
            {"method": "GET", "path": "/health", "description": "Health check"},
            {"method": "GET", "path": "/test", "description": "Test endpoint"},
            {"method": "POST", "path": "/transcribe", "description": "Transcribe audio"}
        ]
    })

if __name__ == '__main__':
    print("=" * 60)
    print("PYTHON VOICE TRANSCRIPTION SERVER")
    print("=" * 60)
    print(f"Model: whisper-{MODEL_SIZE}")
    print(f"Port: 5001")
    print(f"Host: 127.0.0.1")
    print(f"Audio Directory: {os.path.abspath(AUDIO_DIR)}")
    print(f"FFmpeg Available: {check_ffmpeg()}")
    print(f"PyTorch Device: {'CUDA' if torch.cuda.is_available() else 'CPU'}")
    print("\nAvailable languages:")
    for code, name in LANGUAGE_CODES.items():
        print(f"  {code:4} - {name}")
    print("\nEndpoints:")
    print("  GET  /              - Server information")
    print("  GET  /health        - Health check")
    print("  GET  /test          - Test endpoint")
    print("  POST /transcribe    - Transcribe audio file")
    print("\nUsage:")
    print("  Health check:  curl http://127.0.0.1:5001/health")
    print("  Test:          curl http://127.0.0.1:5001/test")
    print("  Transcribe:    curl -X POST -F 'audio=@recording.webm' -F 'language=hi' http://127.0.0.1:5001/transcribe")
    print("=" * 60)
    print("Starting server...")
    print("=" * 60)
    
    try:
        app.run(host='127.0.0.1', port=5001, debug=True)
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"\n❌ ERROR: Port 5001 is already in use!")
            print("   Please kill the existing process:")
            print("   On Windows: netstat -ano | findstr :5001")
            print("   Then: taskkill /PID <PID> /F")
            print("\n   Or use a different port by changing: port=5001")
        else:
            print(f"\n❌ ERROR: {e}")
    except Exception as e:
        print(f"\n❌ ERROR starting server: {e}")