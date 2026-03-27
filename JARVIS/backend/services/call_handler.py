from urllib.parse import urlencode
from fastapi import Request, Response
from twilio.twiml.voice_response import VoiceResponse

def handle_incoming_call(request: Request, base_url: str):
    """
    Generates TwiML for when a user calls the Twilio number.
    It prompts the user to speak.
    """
    response = VoiceResponse()
    response.say("Hello. I am Jarvis, your real-time AI tutor. How can I help you today?")
    # Gather speech input from the user and send to our processing webhook
    gather = response.gather(input='speech', action=f"{base_url}/api/twilio/process", method="POST", speechTimeout='auto')
    return Response(content=str(response), media_type="application/xml")

def process_call_input(speech_result: str, session_id: str, base_url: str, reply_text: str):
    """
    Once Twilio gathers the speech, we process it with our bot and respond.
    """
    response = VoiceResponse()
    
    # We could just pass the reply_text to Twilio's say, or use our ElevenLabs audio URL
    # Twilio's say is faster but less realistic. For a realistic voice, we'd host the audio and use <Play>.
    # Here we use <Say> for simplicity, but in a production ElevenLabs setup, you'd route to an endpoint serving the TTS MP3.
    
    # We'll use <Say> with Amazon Polly Neural for now or <Play> an endpoint.
    # Let's generate a Play URL pointing to our backend TTS cache.
    encoded_text = urlencode({"text": reply_text})
    play_url = f"{base_url}/api/twilio/play_audio?{encoded_text}"
    
    response.play(play_url)
    
    # Then listen again to keep conversation going
    gather = response.gather(input='speech', action=f"{base_url}/api/twilio/process", method="POST", speechTimeout='auto')
    
    return Response(content=str(response), media_type="application/xml")
