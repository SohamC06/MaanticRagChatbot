"""Thin wrapper over the shared fastembed functions, so ingestion and retrieval use one model."""
from rag.embeddings import embed_passages, embed_query


def generate_embeddings(chunks):
    return embed_passages([chunk.page_content for chunk in chunks])


def generate_query_embedding(query):
    return embed_query(query)
