import io
import uuid
import tempfile
import os
from fastapi import APIRouter, UploadFile, File, Form, Request, HTTPException
from fastapi.responses import Response, JSONResponse

from backend.services.speech_to_text import transcribe_audio
from backend.services.ai_brain import process_message
from backend.services.text_to_speech import generate_speech
from backend.services.image_vision import analyze_image
from backend.services.call_handler import handle_incoming_call, process_call_input

router = APIRouter()

@router.post("/chat")
async def chat_endpoint(
    audio_file: UploadFile = File(...),
    session_id: str = Form(""),
    language: str = Form("English"),
    mode: str = Form("Intermediate")
):
    """
    Receives user voice, transcripts it, gets AI response, and returns audio response.
    """
    if not session_id:
        session_id = str(uuid.uuid4())
        
    try:
        # Save audio file temporarily for STT
        fd, temp_audio_path = tempfile.mkstemp(suffix=".wav")
        with os.fdopen(fd, 'wb') as temp_audio:
            content = await audio_file.read()
            temp_audio.write(content)
            
        # 1. Speech to text
        user_text = transcribe_audio(temp_audio_path)
        os.remove(temp_audio_path)
        
        if not user_text:
            return JSONResponse({"error": "Failed to transcribe audio or empty audio"}, status_code=400)
            
        # 2. Process via AI Brain (LLM)
        ai_reply = process_message(session_id, user_text, language, mode)
        
        # 3. Text to Speech
        # Choose voice ID based on language maybe; keeping static for now
        audio_response_bytes = generate_speech(ai_reply)
        
        # Return multipart data (or just text + TTS file URL).
        # We can return JSON with base64 audio, or just return headers
        import base64
        audio_base64 = base64.b64encode(audio_response_bytes).decode('utf-8')
        
        return JSONResponse({
            "session_id": session_id,
            "user_transcript": user_text,
            "ai_response": ai_reply,
            "audio_base64": audio_base64
        })

    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")


@router.post("/vision")
async def vision_endpoint(
    image_file: UploadFile = File(...),
    prompt: str = Form("Explain what is in this image."),
    language: str = Form("English"),
    mode: str = Form("Intermediate")
):
    """
    Analyzes an image and returns a text and audio explanation.
    """
    try:
        # Save image file temporarily for Vision
        fd, temp_image_path = tempfile.mkstemp(suffix=".png")
        with os.fdopen(fd, 'wb') as temp_image:
            content = await image_file.read()
            temp_image.write(content)

        # Process via Vision model
        ai_vision_analysis = analyze_image(temp_image_path, prompt)
        os.remove(temp_image_path)
        
        # Now adapt via Brain for Teacher Mode / Language
        session_id = str(uuid.uuid4())
        formatted_reply = process_message(session_id, f"Based on the following image analysis, explain it as a teacher: {ai_vision_analysis}", language, mode)
        
        # TTS
        audio_response_bytes = generate_speech(formatted_reply)
        import base64
        audio_base64 = base64.b64encode(audio_response_bytes).decode('utf-8')

        return JSONResponse({
            "session_id": session_id,
            "ai_response": formatted_reply,
            "audio_base64": audio_base64
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal Server Error")


# --- Twilio Webhooks ---

@router.api_route("/twilio/incoming", methods=["GET", "POST"])
async def twilio_incoming(request: Request):
    """
    Initial webhook for Twilio Call.
    """
    base_url = str(request.base_url).rstrip("/")
    return handle_incoming_call(request, base_url)


@router.post("/twilio/process")
async def twilio_process(request: Request):
    """
    Receives speech gathered from Twilio and processes it.
    """
    form_data = await request.form()
    speech_result = form_data.get("SpeechResult", "")
    call_sid = form_data.get("CallSid", "")
    base_url = str(request.base_url).rstrip("/")
    
    if not speech_result:
        from twilio.twiml.voice_response import VoiceResponse
        resp = VoiceResponse()
        resp.say("I didn't catch that. Could you please repeat?")
        resp.gather(input='speech', action=f"{base_url}/api/twilio/process", method="POST", speechTimeout='auto')
        return Response(content=str(resp), media_type="application/xml")
        
    ai_reply = process_message(call_sid, speech_result)
    return process_call_input(speech_result, call_sid, base_url, ai_reply)


@router.get("/twilio/play_audio")
async def twilio_play_audio(text: str):
    """
    Returns an MP3 file generated on-the-fly for Twilio to <Play>.
    """
    audio_bytes = generate_speech(text)
    return Response(content=audio_bytes, media_type="audio/mpeg")
