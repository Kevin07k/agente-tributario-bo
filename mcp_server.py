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
    Usa RAG local para responder basándose en los PDFs del directorio 'documentos/'.
    """
    try:
        rag_response = query_rag(query, k=3)
        results = rag_response.get("contexto_local", [])
        
        if not results:
            return "No se encontraron resultados en la base de datos local. Por favor, asegúrate de haber colocado PDFs en 'documentos/' y haber ejecutado 'python ingest.py' para indexar."
        
        response_text = "### Resultados locales encontrados:\n\n"
        for i, res in enumerate(results, 1):
            response_text += f"{i}. **Fuente:** {res['source']}\n"
            response_text += f"   **Contenido:** {res['content']}\n\n"
        return response_text
    except Exception as e:
        return f"Error al realizar la consulta local: {str(e)}"

@mcp.tool()
def buscar_normativa_web(query: str) -> str:
    """
    Busca información actualizada sobre leyes, reglamentos y resoluciones de impuestos en Bolivia
    en tiempo real usando el motor de búsqueda semántica Exa.
    Útil para normativas muy recientes o información que no está en la base de datos local.
    """
    try:
        search_res = search_bolivian_laws(query, num_results=3)
        if search_res["status"] == "error":
            return f"Error en la búsqueda web: {search_res['message']}"
        
        results = search_res.get("results", [])
        if not results:
            return "No se encontraron resultados en la web para esta consulta en dominios oficiales de Bolivia."
        
        response_text = "### Resultados web encontrados en tiempo real (Exa):\n\n"
        for i, res in enumerate(results, 1):
            response_text += f"{i}. **Título:** {res['title']}\n"
            response_text += f"   **Enlace:** {res['url']}\n"
            response_text += f"   **Fecha:** {res['published_date']}\n"
            response_text += f"   **Resumen:** {res['snippet']}\n\n"
        return response_text
    except Exception as e:
        return f"Error en la consulta web: {str(e)}"

if __name__ == "__main__":
    mcp.run()
