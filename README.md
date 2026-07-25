# ⚖️ Asistente Legal y Tributario Boliviano (TributoAI)

Este es el repositorio del MVP para un Asistente Inteligente especializado en resolver dudas tributarias y legales del Servicio de Impuestos Nacionales (SIN) de Bolivia, utilizando una arquitectura RAG 100% local.

## 🚀 Requisitos Previos
- Python 3.10 o superior instalado.
- Documentos oficiales en PDF (ej. Ley 843, Resoluciones) que desees consultar.

## 🛠️ Instalación y Configuración

**1. Clonar o entrar al repositorio**
```bash
cd buildathon
```

**2. Crear y activar el entorno virtual**
```bash
python3 -m venv .venv
source .venv/bin/activate  # En Linux/Mac
# .venv\Scripts\activate   # En Windows
```

**3. Instalar dependencias**
```bash
pip install -r requirements.txt
```

**4. Configurar Variables de Entorno**
Copia el archivo de ejemplo para crear tu propio archivo `.env`:
```bash
cp .env.example .env
```
Abre el archivo `.env` e ingresa tus llaves de API (Groq, Exa, ElevenLabs).

---

## 📚 Poblar la Base de Datos Local (RAG)

1. Coloca tus archivos PDF de la normativa boliviana dentro de la carpeta `documentos/`.
2. Ejecuta el script de ingesta para procesar los PDFs y generar los embeddings vectoriales:
```bash
python ingest.py
```
*(Verás un mensaje de éxito indicando cuántos fragmentos se indexaron en `vector_db/`)*.

---

## 💻 Arrancar la Interfaz Web (Streamlit)

Para levantar el asistente con interfaz gráfica y chatear con él:
```bash
streamlit run app.py
```
Se abrirá automáticamente en tu navegador en `http://localhost:8501`.

---

## ⚙️ Arrancar el Servidor MCP (Opcional)

Si deseas utilizar las herramientas del asistente a través del protocolo MCP (por ejemplo, para integrarlo con Claude Desktop u otros clientes compatibles):
```bash
python mcp_server.py
```
