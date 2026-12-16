from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_documents(document):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=250
    )
    chunk = text_splitter.split_documents(document)

    return chunk