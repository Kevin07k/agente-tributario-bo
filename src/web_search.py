import os
from dotenv import load_dotenv
from exa_py import Exa

load_dotenv()

# Dominios oficiales e informativos de Bolivia relevantes para temas legales y tributarios
BOLIVIAN_DOMAINS = [
    "impuestos.gob.bo",             # Servicio de Impuestos Nacionales (SIN)
    "gacetaoficialdebolivia.gob.bo", # Gaceta Oficial del Estado Plurinacional
    "lexivox.org",                  # Portal de legislación de Bolivia
    "senado.gob.bo",                # Cámara de Senadores de Bolivia
    "diputados.bo",                 # Cámara de Diputados de Bolivia
    "aduana.gob.bo"                 # Aduana Nacional de Bolivia (temas arancelarios/importaciones)
]

def get_exa_client():
    """Retorna el cliente de Exa si la API Key está configurada."""
    api_key = os.getenv("EXA_API_KEY")
    if not api_key:
        return None
    return Exa(api_key=api_key)

def search_bolivian_laws(query, num_results=3, search_web_general=False):
    """
    Realiza una búsqueda semántica usando Exa.
    Por defecto, busca en dominios de confianza de Bolivia.
    Si search_web_general es True, busca en toda la web.
    """
    exa = get_exa_client()
    if not exa:
        return {"status": "error", "message": "Falta la API Key de Exa (EXA_API_KEY) en el archivo .env"}

    try:
        # Búsqueda semántica (neural)
        if not search_web_general:
            # Buscar limitando a los dominios bolivianos de leyes e impuestos
            result = exa.search_and_contents(
                query,
                type="neural",
                num_results=num_results,
                include_domains=BOLIVIAN_DOMAINS,
                highlights={"num_sentences": 3}
            )
        else:
            # Búsqueda general en la web en caso de requerir un alcance mayor
            result = exa.search_and_contents(
                query,
                type="neural",
                num_results=num_results,
                highlights={"num_sentences": 3}
            )
            
        # Formatear resultados
        formatted_results = []
        if hasattr(result, 'results'):
            for item in result.results:
                # Extraer texto de highlights si existe, sino usar texto general
                snippet = ""
                if hasattr(item, 'highlights') and item.highlights:
                    snippet = " ... ".join(item.highlights)
                elif hasattr(item, 'text') and item.text:
                    snippet = item.text[:500] + "..."
                else:
                    snippet = "No hay snippet disponible."
                    
                formatted_results.append({
                    "title": getattr(item, 'title', 'Documento Web'),
                    "url": getattr(item, 'url', ''),
                    "snippet": snippet,
                    "published_date": getattr(item, 'published_date', 'Fecha no disponible')
                })
                
        # Si no hubo resultados en los dominios específicos y no era una búsqueda general,
        # intentamos una búsqueda general para asegurar respuesta.
        if not formatted_results and not search_web_general:
            return search_bolivian_laws(query, num_results=num_results, search_web_general=True)

        return {"status": "success", "results": formatted_results}
        
    except Exception as e:
        return {"status": "error", "message": f"Error al buscar en Exa: {str(e)}"}
