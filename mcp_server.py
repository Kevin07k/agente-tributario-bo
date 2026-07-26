import os
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from src.rag import query_rag
from src.web_search import search_bolivian_laws

load_dotenv()

# Inicializar el servidor FastMCP
mcp = FastMCP("Asistente Legal y Tributario Boliviano")

@mcp.tool()
def consultar_normativa_local(query: str) -> str:
    """
    Consulta la base de datos vectorial local con leyes y normativas tributarias
    del SIN de Bolivia (como la Ley 843, Código Tributario, RNDs indexadas).
    Devuelve la respuesta basada estrictamente en los PDFs locales. NUNCA llama a la web.
    """
    try:
        rag_response = query_rag(query, k=5)
        results = rag_response.get("contexto_local", [])
        
        if not results:
            return "No se encontraron resultados en la base de datos local. Por favor, asegúrate de haber colocado PDFs en 'documentos/' y haber ejecutado 'python ingest.py' para indexar."
        
        response_text = "### Resultados locales encontrados (PDFs):\n\n"
        for i, res in enumerate(results, 1):
            response_text += f"{i}. **Fuente:** {res['source']}\n"
            response_text += f"   **Contenido:** {res['content']}\n\n"
        return response_text
    except Exception as e:
        return f"Error al realizar la consulta local: {str(e)}"

@mcp.tool()
def consultar_asistente_hibrido(query: str) -> str:
    """
    Busca información combinando la base de datos local de PDFs (leyes principales)
    y una búsqueda web en tiempo real (normativas recientes, RNDs nuevas en impuestos.gob.bo).
    Sintetiza y retorna una respuesta combinada citando ambas fuentes.
    """
    try:
        response_text = "### 📚 Resultados de la Consulta Híbrida\n\n"

        # 1. Búsqueda Local (RAG)
        response_text += "#### 🏠 Fuentes Locales (PDFs Base):\n"
        try:
            rag_response = query_rag(query, k=3)
            local_results = rag_response.get("contexto_local", [])
            if local_results:
                for i, res in enumerate(local_results, 1):
                    response_text += f"{i}. **Fuente:** {res['source']}\n"
                    response_text += f"   **Fragmento:** {res['content']}\n\n"
            else:
                response_text += "No se encontraron fragmentos relevantes en la base local.\n\n"
        except Exception as e_local:
            response_text += f"Error en búsqueda local: {str(e_local)}\n\n"

        # 2. Búsqueda Web (Exa)
        response_text += "#### 🌐 Fuentes Web en Tiempo Real (Exa API):\n"
        try:
            search_res = search_bolivian_laws(query, num_results=3)
            if search_res.get("status") == "error":
                response_text += f"Error en la búsqueda web: {search_res.get('message')}\n\n"
            else:
                web_results = search_res.get("results", [])
                if web_results:
                    for i, res in enumerate(web_results, 1):
                        response_text += f"{i}. **Título:** {res['title']}\n"
                        response_text += f"   **Enlace:** {res['url']}\n"
                        response_text += f"   **Resumen:** {res['snippet']}\n\n"
                else:
                    response_text += "No se encontraron resultados relevantes en la web oficial boliviana.\n\n"
        except Exception as e_web:
            response_text += f"Error en búsqueda web: {str(e_web)}\n\n"

        return response_text
    except Exception as e:
        return f"Error general en el asistente híbrido: {str(e)}"

if __name__ == "__main__":
    mcp.run()
