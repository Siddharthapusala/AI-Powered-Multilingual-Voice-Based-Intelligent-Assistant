import json
import uuid
from typing import List, Dict, Optional
from openai import OpenAI
from config.settings import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

# Simple in-memory storage for user sessions (converstion continuity)
# Structure: { session_id: [ {"role": "system", "content": ...}, {"role": "user", "content": ...} ] }
sessions: Dict[str, List[Dict[str, str]]] = {}

def get_system_prompt(language: str = "English", mode: str = "Intermediate") -> str:
    """
    Returns the dynamic system prompt based on language and teaching mode.
    """
    base_prompt = (
        "You are JARVIS, a highly intelligent, real-time multilingual AI voice tutor. "
        "You behave like a patient and knowledgeable human teacher. "
    )

    mode_prompts = {
        "Beginner": "Explain concepts very simply, using basic analogies. Break down every topic into small digestible steps. Do not use jargon.",
        "Intermediate": "Explain concepts clearly with some depth, using relevant examples. Assume the user has basic knowledge. Give step-by-step guidance.",
        "Advanced": "Explain concepts in comprehensive detail. Use advanced terminology where appropriate, but remain clear and structured."
    }

    mode_instruction = mode_prompts.get(mode, mode_prompts["Intermediate"])

    language_instruction = f"IMPORTANT: You MUST always respond ONLY in the {language} language. Keep the tone natural and conversational."

    style_instruction = (
        "Keep your responses relatively concise so they can be spoken quickly and naturally. "
        "Respond in 1-2 paragraphs max unless asking for more details. "
        "If the user says 'Stop', acknowledge it and wait. "
        "If the user says 'Continue', resume your previous explanation. "
        "If the user says 'Explain again', re-explain the last topic. "
        "If the user says 'Simplify', explain the last topic in simpler terms."
    )

    return f"{base_prompt}\n\n{mode_instruction}\n\n{style_instruction}\n\n{language_instruction}"


def process_message(session_id: str, text: str, language: str = "English", mode: str = "Intermediate") -> str:
    """
    Processes a user text message using GPT-4o-mini and maintains conversation context.
    """
    if not session_id:
        session_id = str(uuid.uuid4())

    if session_id not in sessions:
        # Initialize session with system prompt
        sessions[session_id] = [
            {"role": "system", "content": get_system_prompt(language, mode)}
        ]
    else:
        # Update system prompt dynamically if language or mode changed
        sessions[session_id][0] = {"role": "system", "content": get_system_prompt(language, mode)}

    sessions[session_id].append({"role": "user", "content": text})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=sessions[session_id],
            max_tokens=300,
            temperature=0.7
        )
        
        reply = response.choices[0].message.content
        sessions[session_id].append({"role": "assistant", "content": reply})
        
        # Limit history to prevent large context windows (keep system prompt + last 10 messages)
        if len(sessions[session_id]) > 11:
            sessions[session_id] = [sessions[session_id][0]] + sessions[session_id][-10:]
            
        return reply
    except Exception as e:
        print(f"Error in LLM processing: {e}")
        return "I'm having trouble thinking right now."
