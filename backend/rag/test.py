from backend.rag.retriever import retrieve_documents
from backend.auth.router import get_allowed_document

user_id = 2


allowed_documents = get_allowed_document(user_id)

allowed_document_ids = []

for document in allowed_documents["documents"]:
    allowed_document_ids.append(document["document_id"])

print("Authorized Document IDs:", allowed_document_ids)


while True:

    question = input("\nAsk your question (type 'exit' to quit): ")

    if question.lower() == "exit":
        print("Exiting RAG retrieval...")
        break

    results = retrieve_documents(
        question=question,
        allowed_document_ids=allowed_document_ids
    )

    if not results:
        print("No relevant documents found.")
        continue

    for index, doc in enumerate(results):

        print(f"\n========== RESULT {index + 1} ==========")
        print("Document ID:", doc.metadata["document_id"])
        print("Title:", doc.metadata["title"])
        print("Content:", doc.page_content)