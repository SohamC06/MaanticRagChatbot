"""Shared text embedding and reranking models.

The models are loaded once and cached. Ingestion and search must use the same embedding
model so that stored vectors and question vectors can be compared correctly.
"""
from functools import lru_cache

from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

from backend import config


@lru_cache
def _embedder():
    """Create the embedding model only the first time it is requested."""
    return TextEmbedding(config.EMBED_MODEL)


@lru_cache
def _reranker():
    """Create the reranking model only the first time it is requested."""
    return TextCrossEncoder(config.RERANK_MODEL)


def embed_passages(texts: list[str]):
    """Convert document chunks into one vector per passage."""
    return list(_embedder().embed(texts))


def embed_query(query: str):
    # BGE uses an instruction on the query side only, not while embedding stored passages.
    return next(iter(_embedder().embed([config.QUERY_PREFIX + query])))


def rerank_scores(query: str, passages: list[str]) -> list[float]:
    """Score each candidate passage for relevance to the original question."""
    return list(_reranker().rerank(query, passages))
