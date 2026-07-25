import os
import requests
from dotenv import load_dotenv

load_dotenv()

def generate_voice(text, voice_id="21m00Tcm4TlvDq8ikWAM", model_id="eleven_multilingual_v2"):
    """
    Convierte texto a audio utilizando la API de ElevenLabs.
    Retorna bytes de audio (MP3) o None si falla.
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"status": "error", "message": "Falta la API Key de ElevenLabs (ELEVENLABS_API_KEY) en el archivo .env"}

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }
    
    data = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            return {"status": "success", "audio_bytes": response.content}
        else:
            return {
                "status": "error", 
                "message": f"Error de ElevenLabs ({response.status_code}): {response.text}"
            }
    except Exception as e:
        return {"status": "error", "message": f"Error de conexión con ElevenLabs: {str(e)}"}
