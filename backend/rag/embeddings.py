"""Models are loaded once, on first use. Ingestion must use embed_passages too."""
from functools import lru_cache

from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

import config


@lru_cache
def _embedder():
    return TextEmbedding(config.EMBED_MODEL)


@lru_cache
def _reranker():
    return TextCrossEncoder(config.RERANK_MODEL)


def embed_passages(texts: list[str]):
    return list(_embedder().embed(texts))


def embed_query(query: str):
    # BGE uses an instruction on the query side only
    return next(iter(_embedder().embed([config.QUERY_PREFIX + query])))


def rerank_scores(query: str, passages: list[str]) -> list[float]:
    return list(_reranker().rerank(query, passages))
