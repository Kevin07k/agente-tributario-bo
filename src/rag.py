import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

VECTOR_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vector_db")
DOCUMENTOS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "documentos")

def get_embeddings():
    """Retorna el modelo de embeddings a utilizar."""
    # Usamos un modelo multilingüe ligero de HuggingFace que corre localmente
    return HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

def ingest_documents():
    """Lee todos los archivos PDF en documentos/, los procesa y guarda en vector_db/."""
    embeddings = get_embeddings()

    if not os.path.exists(DOCUMENTOS_DIR):
        os.makedirs(DOCUMENTOS_DIR)

    pdf_files = [f for f in os.listdir(DOCUMENTOS_DIR) if f.endswith(".pdf")]
    if not pdf_files:
        return {"status": "warning", "message": f"No se encontraron archivos PDF en la carpeta {DOCUMENTOS_DIR}."}

    # Cargar PDFs
    print("📖 Extrayendo texto de los archivos PDF (esto puede tomar 1 a 2 minutos)...")
    loader = PyPDFDirectoryLoader(DOCUMENTOS_DIR)
    docs = loader.load()
    
    if not docs:
        return {"status": "warning", "message": "No se pudo extraer texto de los PDFs encontrados."}

    print(f"📄 Se cargaron {len(docs)} páginas en total.")

    # Dividir el texto en chunks
    print("✂️ Dividiendo texto en fragmentos (chunks)...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        add_start_index=True,
    )
    chunks = text_splitter.split_documents(docs)
    print(f"🧩 Se crearon {len(chunks)} fragmentos de texto.")

    # Crear e Indexar en FAISS
    print("🧠 Calculando embeddings vectoriales y guardando en FAISS (procesando en CPU)...")
    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(VECTOR_DB_DIR)

    return {
        "status": "success",
        "message": f"Se procesaron {len(pdf_files)} PDFs con éxito y se crearon {len(chunks)} fragmentos.",
        "num_files": len(pdf_files),
        "num_chunks": len(chunks)
    }

def load_vectorstore():
    """Carga la base de datos vectorial local si existe."""
    embeddings = get_embeddings()
    if not embeddings:
        return None
    
    # Comprobar si existe el archivo index.faiss en el directorio de la BD vectorial
    faiss_file = os.path.join(VECTOR_DB_DIR, "index.faiss")
    if os.path.exists(faiss_file):
        try:
            return FAISS.load_local(VECTOR_DB_DIR, embeddings, allow_dangerous_deserialization=True)
        except Exception as e:
            print(f"Error al cargar la BD vectorial: {e}")
            return None
    return None

def evaluar_relevancia_local(results, threshold=1.65) -> bool:
    """
    Determina si los resultados encontrados en FAISS son suficientemente relevantes.
    Con distancia L2 (por defecto en FAISS de LangChain), un score más bajo es mejor.
    Si al menos 2 fragmentos tienen un score MENOR al threshold, 
    se considera de alta confianza (para cubrir preguntas compuestas).
    """
    if not results:
        return False
    # Contar cuántos resultados son relevantes
    validos = sum(1 for res in results if res["score"] < threshold)
    return validos >= 2

def query_rag(query, k=8):
    """
    Realiza una consulta a la base de datos vectorial local.
    Retorna un diccionario con el contexto local y un indicador de confianza.
    """
    vector_store = load_vectorstore()
    if not vector_store:
        return {"contexto_local": [], "confianza_alta": False}

    # Búsqueda de similitud con puntuación
    results_with_scores = vector_store.similarity_search_with_score(query, k=k)
    
    formatted_results = []
    for doc, score in results_with_scores:
        # Extraer metadatos
        source = os.path.basename(doc.metadata.get("source", "Documento desconocido"))
        page = doc.metadata.get("page", 0) + 1  # 1-indexed para el usuario
        
        formatted_results.append({
            "content": doc.page_content,
            "source": f"{source} (Pág. {page})",
            "score": float(score)
        })
        
    confianza = evaluar_relevancia_local(formatted_results, threshold=1.65)
        
    return {
        "contexto_local": formatted_results,
        "confianza_alta": confianza
    }
