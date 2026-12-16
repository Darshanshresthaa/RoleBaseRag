from backend.rag.vectorstore import load_or_create_vector_db
from backend.rag.loaders import load_all_documents
from backend.rag.chunking import split_documents

from backend.auth.router import get_allowed_document

vector_store = load_or_create_vector_db()


def retrieve_documents(question: str, user_id: int, vector_store):

    allowed_documents = get_allowed_document(user_id)

    allowed_document_ids = []

    for document in allowed_documents["documents"]:
        allowed_document_ids.append(document["document_id"])

    if not allowed_document_ids:
        return []

    results = vector_store.similarity_search(
        query=question,
        k=5,
        filter={
            "document_id": {
                "$in": allowed_document_ids
            }
        }
    )

    return results
