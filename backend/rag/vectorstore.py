from pathlib import Path
from langchain_chroma import Chroma

from backend.rag.embedding import get_embedding_model
from backend.rag.loaders import load_all_documents
from backend.rag.chunking import split_documents


def load_or_create_vector_db():

    embed_model = get_embedding_model()

    vector_store = Chroma(
        collection_name="Workspace_Knowledge",
        embedding_function=embed_model,
        persist_directory="./chroma"
    )

    if vector_store._collection.count() > 0:

        print("Loading existing ChromaDB...")

        return vector_store

    print("No existing data found. Creating ChromaDB...")

    documents = load_all_documents(
        "Nexus_Workspace_Docs/knowledge_base"
    )

    chunks = split_documents(documents)

    vector_store.add_documents(documents=chunks)

    print("ChromaDB created successfully!")

    return vector_store