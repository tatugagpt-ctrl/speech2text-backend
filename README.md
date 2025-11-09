# Speech-to-Text Backend

A FastAPI-based backend service for speech-to-text and text-to-speech conversion using Vosk and gTTS.

## Features

- **Speech-to-Text (STT)**: Convert audio files to text using Vosk Uzbek model
- **Text-to-Speech (TTS)**: Convert text to audio using Google Text-to-Speech
- **Authentication**: Token-based authentication for API endpoints
- **Audio Format Support**: Supports multiple audio formats via ffmpeg

## API Endpoints

### Health Check
```
GET /health
```
Returns service status and availability.

### Text-to-Speech
```
POST /tts
Content-Type: application/x-www-form-urlencoded
X-CLASSROOM-TOKEN: your_secret_token

text=Your text here
```
Converts text to speech and returns an MP3 audio file.

### Speech-to-Text
```
POST /stt
Content-Type: multipart/form-data
X-CLASSROOM-TOKEN: your_secret_token

audio=@your_audio_file.mp3
```
Converts audio file to text.

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the server:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Deployment

This application is ready for deployment on Render.com or similar platforms.

## Requirements

- Python 3.8+
- FastAPI
- Vosk
- gTTS
- ffmpeg (handled by imageio-ffmpeg)

## License

MIT License