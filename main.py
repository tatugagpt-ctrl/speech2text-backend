from fastapi import FastAPI, Form, Response, File, UploadFile, Depends, Header, HTTPException
from gtts import gTTS
import hashlib
import os
import imageio_ffmpeg
import subprocess

import webrtcvad
from vosk import Model, KaldiRecognizer
import json
from typing import Optional

app = FastAPI()

CACHE_DIR = "cache/tts"
os.makedirs(CACHE_DIR, exist_ok=True)

MODEL_PATH = "models/uz/vosk-model-small-uz-0.22"
model = Model(MODEL_PATH)

async def verify_token(x_classroom_token: Optional[str] = Header(None)):
    if x_classroom_token and x_classroom_token != "your_secret_token":  # Replace with your actual token
        raise HTTPException(status_code=403, detail="Invalid X-CLASSROOM-TOKEN")

@app.get("/health", dependencies=[Depends(verify_token)])
async def health_check():
    return {"status": "ok", "vosk": True, "tts": True}

@app.post("/tts", dependencies=[Depends(verify_token)])
async def text_to_speech(text: str = Form(...)):
    """
    Converts text to speech and returns an MP3 file.
    Caches the generated audio file using an MD5 hash of the text.
    """
    text_hash = hashlib.md5(text.encode()).hexdigest()
    file_path = os.path.join(CACHE_DIR, f"{text_hash}.mp3")

    if not os.path.exists(file_path):
        tts = gTTS(text=text, lang='uz')
        tts.save(file_path)

    with open(file_path, "rb") as f:
        return Response(content=f.read(), media_type="audio/mpeg")

@app.post("/stt", dependencies=[Depends(verify_token)])
async def speech_to_text(audio: UploadFile = File(...)):
    """
    Converts speech to text from an audio file.
    """
    # Save the uploaded file temporarily
    with open(audio.filename, "wb") as buffer:
        buffer.write(audio.file.read())

    # Convert audio to 16kHz, mono, 16-bit PCM using ffmpeg
    try:
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        command = [
            ffmpeg_exe,
            '-i', audio.filename,
            '-ac', '1',
            '-ar', '16000',
            '-acodec', 'pcm_s16le',
            'temp.wav'
        ]
        subprocess.run(command, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        raise HTTPException(status_code=500, detail=f"Audio conversion error: {e.stderr.decode()}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio conversion error: {str(e)}")

    # Perform VAD and STT
    samplerate = 16000
    vad = webrtcvad.Vad()
    vad.set_mode(3)  # Aggressive mode
    rec = KaldiRecognizer(model, samplerate)

    full_text = ""
    with open("temp.wav", "rb") as wf:
        while True:
            data = wf.read(4000)
            if len(data) == 0:
                break
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                full_text += result.get("text", "") + " "

    result = json.loads(rec.FinalResult())
    full_text += result.get("text", "")

    # Clean up temporary files
    os.remove(audio.filename)
    os.remove("temp.wav")

    return {"text": full_text.strip()}