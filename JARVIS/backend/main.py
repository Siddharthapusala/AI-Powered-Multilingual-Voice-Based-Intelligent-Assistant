from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.api import router as api_router

app = FastAPI(
    title="JARVIS - Real-Time Multilingual AI Voice Tutor",
    description="Backend API for JARVIS Tutor",
    version="1.0.0"
)

# Allow CORS for local frontend (Streamlit / React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "JARVIS Backend is running"}
