import base64
import os
from fastapi import FastAPI, Header, HTTPException, Body
from google import genai
from google.genai import types

app = FastAPI()

# 1. Configuration - Replace with your actual key from AI Studio
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
client = genai.Client(api_key=GEMINI_API_KEY)

# 2. Your custom x-api-key (This goes into the GUVI "Headers" field)
VALID_X_API_KEY = "my_voxverify_secret"

@app.post("/detect")
async def detect_voice(
    x_api_key: str = Header(None), 
    payload: dict = Body(...)
):
    # Security: Check the header key
    if x_api_key != VALID_X_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    # Extract data from the GUVI body
    audio_base64 = payload.get("Audio Base64 Format")
    language = payload.get("Language", "English")
    audio_format = payload.get("Audio Format", "mp3")

    if not audio_base64:
        raise HTTPException(status_code=400, detail="Missing Audio Base64 Format")

    try:
        # Define the system prompt based on your AI Studio work
        prompt = f"Analyze this {language} audio. Is it Human or AI-Generated?"
        
        # Call Gemini with the raw audio bytes
        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=[
                prompt,
                types.Part.from_bytes(
                    data=base64.b64decode(audio_base64),
                    mime_type=f'audio/{audio_format}',
                )
            ],
            config=types.GenerateContentConfig(
                system_instruction="You are VoxVerify AI. Only respond with 'Human' or 'AI-Generated'."
            )
        )
        
        # Ensure result matches the GUVI expected structure
        prediction = "AI-Generated" if "AI" in response.text.upper() else "Human"
        
        return {
            "prediction": prediction,
            "language_detected": language,
            "status": "success"
        }

    except Exception as e:
        return {"error": str(e), "status": "failed"}