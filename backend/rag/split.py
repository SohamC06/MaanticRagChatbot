
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents):
    """
    Splits extracted LangChain Documents into smaller chunks.
    Preserves original document metadata.
    """

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )
    chunks = text_splitter.split_documents(documents)
    # Add a unique sequential index to each chunk and avoid global indexing
    chunk_counters = {}

    for chunk in chunks:
        source = chunk.metadata["source"]
        index = chunk_counters.get(source, 0)
        chunk.metadata["chunk_index"] = index
        chunk_counters[source] = index + 1
    return chunks


# from langchain_core.documents import Document
# from pypdf import PdfReader
# # from ingestion.splitter import split_documents

# reader = PdfReader("Network Layer Services and IP Addressing.pdf")

# documents = []

# for page_number, page in enumerate(reader.pages, start=1):
#     text = page.extract_text() or ""

#     if text.strip():
#         documents.append(
#             Document(
#                 page_content=text,
#                 metadata={
#                     "source": "Network Layer Services and IP Addressing.pdf",
#                     "page": page_number
#                 }
#             )
#         )

# documents = [
#     Document(
#         page_content=(
#             "Maantic implemented a CRM solution for a client. "
#             "The solution improved customer engagement. "
#             "It also automated several sales processes. "
#         ) * 30,
#         metadata={"source": "dummy_case_study.pdf", "page": 0}
#     )
# ]

# chunks = split_documents(documents)

# print("Total chunks:", len(chunks))

# for chunk in chunks:
#     print("\nChunk index:", chunk.metadata["chunk_index"])
#     print("Metadata:", chunk.metadata)
#     print("Content length:", len(chunk.page_content))
#     print("Content:", chunk.page_content[:150])