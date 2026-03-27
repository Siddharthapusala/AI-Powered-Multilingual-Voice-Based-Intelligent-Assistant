import os
from openai import OpenAI
from config.settings import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribes audio using OpenAI's Whisper model.
    """
    try:
        with open(audio_file_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1", 
                file=audio_file,
            )
        return transcript.text
    except Exception as e:
        print(f"Error in STT: {e}")
        return ""
