# JARVIS - Real-Time Multilingual AI Voice Tutor

JARVIS is a real-time AI assistant that behaves like a human tutor. It supports continuous voice conversation, multilingual interaction (English, Telugu, Hindi), image understanding, and a specialized "Teacher Mode" for explaining concepts.

## Features
- Real-Time Voice Conversation (Fast response, interruption support)
- Call-Based Interaction via Twilio
- Multilingual Support (English, Telugu, Hindi)
- Teacher Mode (Step-by-step, simple language, examples)
- Image Understanding (OpenAI Vision)
- Realistic Voice Output (ElevenLabs)

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Rename `.env` and fill in your API keys:
   - `OPENAI_API_KEY`
   - `ELEVENLABS_API_KEY`
   - `TWILIO_ACCOUNT_SID`
   - `TWILIO_AUTH_TOKEN`
   - `TWILIO_PHONE_NUMBER`

3. **Run Backend (FastAPI)**
   ```bash
   # From the JARVIS root folder
   uvicorn backend.main:app --reload
   ```

4. **Run Frontend (React)**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
