#!/usr/bin/env python
import sys
from src.rag import ingest_documents

def main():
    print("====================================================")
    print("⚖️ Ingestador de Documentos - Asistente Legal Boliviano")
    print("====================================================")
    print("Leyendo archivos PDF en el directorio './documentos'...")
    
    result = ingest_documents()
    
    if result["status"] == "success":
        print(f"\n✅ Éxito: {result['message']}")
    elif result["status"] == "warning":
        print(f"\n⚠️ Advertencia: {result['message']}")
        print("Asegúrate de colocar archivos PDF válidos en './documentos/' e intentar de nuevo.")
    else:
        print(f"\n❌ Error: {result['message']}")
        sys.exit(1)

if __name__ == "__main__":
    main()
