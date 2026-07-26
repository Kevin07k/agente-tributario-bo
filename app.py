import os
import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# Cargar variables de entorno locales
load_dotenv()

# Importar funciones de los módulos internos
from src.rag import query_rag, load_vectorstore, ingest_documents
from src.web_search import search_bolivian_laws
from src.voice import generate_voice, limpiar_texto_para_voz

# Configuración inicial de la página
st.set_page_config(
    page_title="TributoAI - Asistente Tributario y Legal Boliviano",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilización premium con CSS personalizado (Glassmorphism & Harmonious Dark/Slate Theme)
st.markdown("""
<style>
    /* Importar fuente premium */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Configuración global de fuentes */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Fondo y degradados generales */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #020617 100%);
        color: #f1f5f9;
    }
    
    /* Glassmorphism para contenedores */
    .glass-card {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    /* Gradiente para el Header del Título */
    .gradient-title {
        background: linear-gradient(90deg, #fbbf24 0%, #f59e0b 50%, #eab308 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        font-size: 2.8rem;
        margin-bottom: 0.2rem;
    }
    
    /* Subtítulo */
    .subtitle {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 1.5rem;
    }
    
    /* Badges de Fuentes y Citas */
    .source-badge {
        background-color: rgba(245, 158, 11, 0.15);
        border: 1px solid rgba(245, 158, 11, 0.4);
        color: #fbbf24;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 500;
        display: inline-block;
        margin: 4px;
    }
    
    .source-badge-web {
        background-color: rgba(59, 130, 246, 0.15);
        border: 1px solid rgba(59, 130, 246, 0.4);
        color: #60a5fa;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 500;
        display: inline-block;
        margin: 4px;
    }
    
    /* Chat inputs y estilo de mensajes */
    .stChatMessage {
        background-color: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 12px !important;
        margin-bottom: 10px !important;
        padding: 15px !important;
    }
</style>
""", unsafe_allow_html=True)

# Inicializar estados de sesión para el Chat
if "messages" not in st.session_state:
    st.session_state.messages = []
if "modo_busqueda" not in st.session_state:
    st.session_state.modo_busqueda = "🏠 Solo Local (PDFs)"
if "activar_voz" not in st.session_state:
    st.session_state.activar_voz = False

# Sidebar - Configuración y Control
with st.sidebar:
    # Mostrar logo generado (ruta absoluta segura)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(base_dir, "logo.png")
    if os.path.exists(logo_path):
        st.image(logo_path, use_container_width=True)
    else:
        st.markdown("<h1 style='text-align: center; color: #fbbf24;'>⚖️</h1>", unsafe_allow_html=True)
        
    st.markdown("<h2 style='text-align: center; color: #fbbf24;'>Panel de Control</h2>", unsafe_allow_html=True)
    
    st.divider()
    
    # Configuración manual de API Keys en caliente si no están en .env
    st.markdown("### 🔑 Credenciales (API Keys)")
    
    # Groq API
    env_groq = os.getenv("GROQ_API_KEY", "")
    input_groq = st.text_input(
        "Groq API Key",
        value=env_groq if env_groq else st.session_state.get("groq_key", ""),
        type="password",
        help="Clave para razonamiento LLM ultrarrápido (gratuita)."
    )
    if input_groq:
        st.session_state["groq_key"] = input_groq
        os.environ["GROQ_API_KEY"] = input_groq

    # Exa
    env_exa = os.getenv("EXA_API_KEY", "")
    input_exa = st.text_input(
        "Exa API Key",
        value=env_exa if env_exa else st.session_state.get("exa_key", ""),
        type="password",
        help="Para búsquedas en tiempo real en la web boliviana."
    )
    if input_exa:
        st.session_state["exa_key"] = input_exa
        os.environ["EXA_API_KEY"] = input_exa

    # ElevenLabs
    env_elevenlabs = os.getenv("ELEVENLABS_API_KEY", "")
    input_elevenlabs = st.text_input(
        "ElevenLabs API Key (Opcional)",
        value=env_elevenlabs if env_elevenlabs else st.session_state.get("elevenlabs_key", ""),
        type="password",
        help="Para síntesis de voz en español boliviano."
    )
    if input_elevenlabs:
        st.session_state["elevenlabs_key"] = input_elevenlabs
        os.environ["ELEVENLABS_API_KEY"] = input_elevenlabs

    st.divider()

    # Estado de la BD Vectorial Local
    st.markdown("### 📂 Base de Datos Vectorial Local")
    db_cargada = load_vectorstore() is not None
    
    if db_cargada:
        st.success("Base de datos vectorial cargada y lista.")
    else:
        st.warning("Base de datos vectorial vacía o no detectada.")
        
    # Ingestar documentos
    if st.button("Indexar PDFs en /documentos"):
        with st.spinner("Indexando documentos..."):
            res = ingest_documents()
            if res["status"] == "success":
                st.success(res["message"])
                st.rerun()
            elif res["status"] == "warning":
                st.warning(res["message"])
            else:
                st.error(res["message"])
                
    st.caption("Coloca los PDFs de leyes en `./documentos/` y presiona el botón para indexarlos.")

    st.divider()
    st.markdown("### ⚙️ Configuración de Consulta")
    
    # Selector de Modo de Búsqueda (Sin delay, directo a session_state)
    modo_seleccionado = st.radio(
        "Modo de Búsqueda:",
        ["🏠 Solo Local (PDFs)", "🌐 Búsqueda Híbrida (Web)"],
        index=0,
        key="radio_modo_sidebar"
    )
    st.session_state.modo_busqueda = modo_seleccionado

    # Toggle de Voz de ElevenLabs
    st.session_state.activar_voz = st.toggle(
        "🔊 Respuesta por Voz",
        value=st.session_state.get("activar_voz", False),
        key="toggle_voz_sidebar"
    )

# Layout Principal de la App
col1, col2 = st.columns([0.15, 0.85])
with col1:
    st.markdown("<div style='font-size: 4rem; text-align: center;'>⚖️</div>", unsafe_allow_html=True)
with col2:
    st.markdown("<div class='gradient-title'>TributoAI Bolivia</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Agente de Inteligencia Artificial para normativa del Servicio de Impuestos Nacionales (SIN) y leyes bolivianas.</div>", unsafe_allow_html=True)

# Sección informativa si no hay API key de Groq
if not os.getenv("GROQ_API_KEY"):
    st.info("💡 **Bienvenido a TributoAI:** Configura tu `GROQ_API_KEY` en el panel lateral o en el archivo `.env` para iniciar el chat con el modelo rápido Llama-3.", icon="🔐")

# Mostrar historial de Chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        # Si tiene citas locales
        if "sources" in msg and msg["sources"]:
            st.markdown("**Fuentes Locales consultadas:**")
            badges = "".join([f"<span class='source-badge'>📖 {src}</span>" for src in msg["sources"]])
            st.markdown(badges, unsafe_allow_html=True)
        # Si tiene citas web
        if "web_sources" in msg and msg["web_sources"]:
            st.markdown("**Fuentes Web en tiempo real:**")
            badges_web = "".join([f"<a href='{src['url']}' target='_blank' style='text-decoration:none;'><span class='source-badge-web'>🌐 {src['title']}</span></a>" for src in msg["web_sources"]])
            st.markdown(badges_web, unsafe_allow_html=True)

        # Si tiene audio
        if "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

# Preguntas Sugeridas / Acceso Rápido
st.markdown("### 💡 Preguntas Sugeridas")
preguntas = [
    "¿Qué es el Impuesto a las Grandes Fortunas (IGF) en Bolivia?",
    "¿Cuáles son las alícuotas del IVA, IT e IUE?",
    "¿Qué es la Facturación Electrónica y qué modalidades existen?",
    "¿Cómo funcionan las facilidades de pago para deudas tributarias?"
]

cols_preguntas = st.columns(len(preguntas))
click_pregunta = None
for i, preg in enumerate(preguntas):
    with cols_preguntas[i]:
        if st.button(preg, key=f"btn_preg_{i}", use_container_width=True):
            click_pregunta = preg

# Entrada del Chat
query = st.chat_input("Escribe tu consulta legal o tributaria sobre Bolivia...")
if click_pregunta:
    query = click_pregunta

# Procesar Entrada del Usuario
if query:
    # Variables de estado actual para la lógica
    usar_exa = (st.session_state.modo_busqueda == "🌐 Búsqueda Híbrida (Web)")
    usar_voz = st.session_state.activar_voz

    # Agregar mensaje del usuario a la pantalla
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)
        
    # Generar Respuesta del Agente
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        status_placeholder = st.empty()
        
        # 1. Recuperar contexto local (RAG)
        local_context = []
        sources = []
        confianza_alta_local = False
        if db_cargada:
            status_placeholder.markdown("🔍 *Consultando base de datos local de leyes...*")
            local_results = query_rag(query, k=8)
            context_list = local_results.get("contexto_local", [])
            confianza_alta_local = local_results.get("confianza_alta", False)
            
            for res in context_list:
                local_context.append(res["content"])
                if res["source"] not in sources:
                    sources.append(res["source"])
                    
            if confianza_alta_local:
                st.markdown("<span style='background-color:#4CAF50; color:white; padding:2px 8px; border-radius:12px; font-size:12px;'>⚡ Respuesta 100% Local</span>", unsafe_allow_html=True)
            elif usar_exa and os.getenv("EXA_API_KEY"):
                st.markdown("<span style='background-color:#f44336; color:white; padding:2px 8px; border-radius:12px; font-size:12px;'>🌐 Fallback Web Activado</span>", unsafe_allow_html=True)
                    
        # 2. Recuperar contexto de la web (Exa)
        web_context = []
        web_sources = []
        # Solo busca en la web si la confianza local es baja y la búsqueda web está habilitada
        if usar_exa and os.getenv("EXA_API_KEY") and not confianza_alta_local:
            status_placeholder.markdown("🌐 *Buscando normativas y RNDs vigentes en internet con Exa...*")
            web_res = search_bolivian_laws(query, num_results=3)
            if web_res["status"] == "success":
                for item in web_res["results"]:
                    web_context.append(item["snippet"])
                    web_sources.append({"title": item["title"], "url": item["url"]})
        
        status_placeholder.markdown("🧠 *Generando respuesta tributaria...*")
        
        # Preparar prompt para LLM
        prompt_context_local = "\n\n---\n\n".join(local_context) if local_context else "No hay documentos locales indexados."
        prompt_context_web = "\n\n---\n\n".join(web_context) if web_context else "No se obtuvieron resultados web."
        
        base_instructions = (
            "Eres un Asistente de IA experto en leyes y tributación boliviana (Servicio de Impuestos Nacionales - SIN).\n"
            "Tu objetivo es explicar la normativa de manera clara, pedagógica y precisa en español.\n"
            "Usa un tono formal, profesional y servicial boliviano.\n"
            "Debes estructurar tus respuestas con viñetas, títulos y negritas para facilitar la lectura.\n\n"
            "INSTRUCCIONES CLAVE:\n"
            "1. Cita explícitamente los documentos y artículos o RNDs donde se sustenta tu respuesta.\n"
            "2. Nunca inventes artículos, leyes ni resoluciones de normativa de directorio (RND).\n"
        )
        
        if usar_exa:
            base_instructions += (
                "3. Diferencia claramente entre la información de los Documentos Locales y la información obtenida de la Búsqueda Web.\n"
                "4. Si un tema no está respaldado en los contextos proveídos, adviértele amablemente al usuario.\n\n"
                "CONTEXTO LOCAL (PDFs del SIN):\n"
                f"{prompt_context_local}\n\n"
                "CONTEXTO WEB EN TIEMPO REAL (Exa):\n"
                f"{prompt_context_web}"
            )
        else:
            base_instructions += (
                "3. Responde utilizando la información legal de los documentos locales adjuntos. Si la información sobre un porcentaje o alícuota general (como el 13% del IVA en Bolivia) es un conocimiento jurídico estándar universal de la Ley 843 y se infiere del contexto, proporciónalo con precisión citando los fragmentos disponibles.\n"
                "4. Si un tema no está respaldado por el contexto, indícalo claramente.\n\n"
                "CONTEXTO LOCAL (PDFs del SIN):\n"
                f"{prompt_context_local}\n"
            )
            
        system_instructions = base_instructions
        
        # Llamar a Groq API (Llama-3)
        try:
            chat = ChatGroq(
                model_name="llama-3.1-8b-instant",
                temperature=0.2,
                groq_api_key=os.getenv("GROQ_API_KEY")
            )
            
            messages_llm = [
                SystemMessage(content=system_instructions),
                HumanMessage(content=query)
            ]
            
            # Obtener respuesta del modelo
            llm_response = chat.invoke(messages_llm)
            answer_text = llm_response.content
            
            # Mostrar la respuesta
            response_placeholder.markdown(answer_text)
            status_placeholder.empty()
            
            # Generar Voz con ElevenLabs si está habilitado
            audio_data = None
            if usar_voz and os.getenv("ELEVENLABS_API_KEY"):
                status_placeholder.markdown("🎙️ *Sintetizando audio con ElevenLabs...*")
                texto_limpio = limpiar_texto_para_voz(answer_text)
                voice_res = generate_voice(texto_limpio)
                if voice_res["status"] == "success":
                    audio_data = voice_res["audio_bytes"]
                    st.audio(audio_data, format="audio/mp3")
                else:
                    st.warning(f"Audio no disponible: {voice_res['message']}")
                status_placeholder.empty()
                
            # Agregar el mensaje al historial
            new_message = {
                "role": "assistant",
                "content": answer_text,
                "sources": sources,
                "web_sources": web_sources,
                "audio": audio_data,
                "show_hybrid_suggestion": not usar_exa
            }
            st.session_state.messages.append(new_message)
            
            # Forzar actualización para renderizar las citas debajo
            st.rerun()
            
        except Exception as e:
            status_placeholder.empty()
            st.error(f"Error al generar respuesta del LLM: {str(e)}")
            st.info("Por favor, verifica que tu Groq API Key esté ingresada y sea válida.")
