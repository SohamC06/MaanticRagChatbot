
from pypdf import PdfReader
from langchain_core.documents import Document

from split import split_documents
from embedding import generate_embeddings,generate_query_embedding
from database import store_embeddings,similarity_search
from pathlib import Path
from pypdf import PdfReader
from langchain_core.documents import Document

DOCUMENTS_DIR = Path(__file__).parent / "documents"

def load_documents():

    documents = []
    pdf_files = sorted(DOCUMENTS_DIR.rglob("*.pdf"))
    print(f"Found {len(pdf_files)} PDF files.")

    for pdf_path in pdf_files:
        print(f"Loading: {pdf_path.name}")
        reader = PdfReader(str(pdf_path))
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": str(pdf_path.relative_to(DOCUMENTS_DIR)),
                            "page": page_number
                        }
                    )
                )
    print(f"Extracted {len(documents)} pages.")
    return documents

#ingestion
def ingest_documents():
    documents = load_documents()
    if not documents:
        print("No documents to ingest.")
        return
    chunks = split_documents(documents)
    print("Total chunks:", len(chunks))
    embeddings = generate_embeddings(chunks)
    # print("Embedding shape:", embeddings.shape)
    store_embeddings(chunks, embeddings)


# RETRIEVAL (only similarity search)
def search_document(query):
    query_embedding = generate_query_embedding(query)
    results = similarity_search(query_embedding, limit=3)
    print("\nSearch results:")
    for result in results:
        content, source, page, chunk_index, similarity = result
        print("\n---------------------------")
        print("Similarity:", round(float(similarity), 4))
        print("Source:", source)
        print("Page:", page)
        print("Chunk:", chunk_index)
        print("Content:", content)

if __name__ == "__main__":
    ingest_documents()
    while True:
        query = input("\nEnter your question (or 'exit'): ")
        if query.lower() == "exit":
            break
        search_document(query)
