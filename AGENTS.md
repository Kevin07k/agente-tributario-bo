# ⚖️ Asistente Legal y Tributario Boliviano - Hackathon Context

## 📌 Visión del Proyecto
Desarrollar un MVP de un Agente IA con arquitectura RAG (Retrieval-Augmented Generation) 100% local para resolver dudas tributarias y legales del Servicio de Impuestos Nacionales (SIN) de Bolivia para emprendedores y ciudadanos.

---

## 🎯 Caso de Uso y Problema
En Bolivia, entender la normativa tributaria (Ley 843, Código Tributario Ley 2492, Resoluciones de Normativa de Directorio - RND) es complejo. El usuario promedio no lee los PDFs oficiales. Este asistente permite hacer preguntas en lenguaje natural y obtener respuestas precisas fundamentadas en la ley vigente.

---

## 🛠️ Stack Tecnológico Planificado
* **Lenguaje:** Python
* **Ingesta / Parsing:** PyPDF / LangChain / FAISS (guardado localmente en `./vector_db`)
* **Modelo LLM:** Groq API (Llama 3.1) predeterminado por velocidad, OpenAI/Anthropic como alternativas (vía variables de entorno)
* **Protocolo de Contexto:** MCP (Model Context Protocol) para exponer la herramienta de consulta RAG
* **Integraciones de APIs:** Exa API (búsqueda web semántica en tiempo real) y ElevenLabs API (síntesis de voz para las respuestas)
* **Frontend:** Streamlit (`app.py` ejecutándose en `localhost:8501`)

---

## 📂 Estructura del Proyecto Deseada
* `documentos/`: Carpeta con los PDFs oficiales del SIN.
* `vector_db/`: Directorio donde residen los embeddings de los PDFs.
* `ingest.py`: Script para parsear PDFs y poblar la BD vectorial.
* `mcp_server.py`: Servidor MCP que define las herramientas de consulta legal.
* `app.py`: Interfaz de chat en Streamlit para la Demo.
* `.env`: Claves de API (`OPENAI_API_KEY`).

---

## 📐 Reglas de Desarrollo y Tono para la IA
1. **Enfoque Local:** Todo debe estar optimizado para correr localmente sin depender de infraestructura en la nube compleja ni despliegues (Zero Deploy).
2. **Contexto Boliviano:** La IA debe priorizar la terminología técnica del SIN de Bolivia (ej. RND, Facturación Electrónica, IUE, IVA, IT, Facilidades de Pago).
3. **Citar Fuentes:** Cualquier respuesta generada debe citar explícitamente el documento y artículo o resolución de donde extrajo la información.
4. **Código Limpio:** Mantener las funciones modulares y con comentarios claros en español.
