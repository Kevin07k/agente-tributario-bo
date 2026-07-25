import os
import requests
import re
from dotenv import load_dotenv

load_dotenv()

def limpiar_texto_para_voz(texto: str) -> str:
    """
    Limpia el texto de caracteres de markdown y extrae un fragmento narrativo
    coherente (máximo 2 párrafos) apto para ser leído por TTS.
    """
    # 1. Eliminar secciones de fuentes o referencias
    texto = re.split(r'Fuentes Locales consultadas:|Fuentes Web en tiempo real:|### Resultados', texto, flags=re.IGNORECASE)[0]
    
    # 2. Eliminar marcas de markdown (*, #, _, `, etc)
    texto = re.sub(r'[*#_`~]', '', texto)
    
    # 3. Eliminar viñetas numéricas y de lista
    texto = re.sub(r'^\s*[-*+]\s+', '', texto, flags=re.MULTILINE)
    texto = re.sub(r'^\s*\d+\.\s+', '', texto, flags=re.MULTILINE)
    
    # 4. Eliminar URLs
    texto = re.sub(r'http\S+', '', texto)
    
    # Extraer los primeros 2 párrafos coherentes
    parrafos = [p.strip() for p in texto.split('\n\n') if p.strip()]
    texto_narrativo = " ".join(parrafos[:2])
    
    # Limitar longitud y asegurar que termine en punto si es muy largo
    if len(texto_narrativo) > 800:
        cortado = texto_narrativo[:800]
        ultimo_punto = cortado.rfind('.')
        if ultimo_punto != -1:
            texto_narrativo = cortado[:ultimo_punto + 1]
        else:
            texto_narrativo = cortado
            
    return texto_narrativo.strip()

def generate_voice(text, voice_id="21m00Tcm4TlvDq8ikWAM", model_id="eleven_multilingual_v2"):
    """
    Convierte texto a audio utilizando la API de ElevenLabs.
    Retorna bytes de audio (MP3) o None si falla.
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"status": "error", "message": "Falta la API Key de ElevenLabs (ELEVENLABS_API_KEY) en el archivo .env"}

    # Limpiamos el texto preventivamente
    clean_text = limpiar_texto_para_voz(text)
    if not clean_text:
        return {"status": "error", "message": "El texto procesado está vacío tras la limpieza."}

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }
    
    data = {
        "text": clean_text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            # Validar que ElevenLabs retornó audio real (el buffer no está casi vacío)
            if len(response.content) < 500:
                return {"status": "error", "message": "ElevenLabs devolvió un buffer muy pequeño (posible corte por formato inválido)."}
            return {"status": "success", "audio_bytes": response.content}
        else:
            return {
                "status": "error", 
                "message": f"Error de ElevenLabs ({response.status_code}): {response.text}"
            }
    except Exception as e:
        return {"status": "error", "message": f"Error de conexión con ElevenLabs: {str(e)}"}
