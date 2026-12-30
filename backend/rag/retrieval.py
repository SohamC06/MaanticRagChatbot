"""Hybrid retrieval: permission-filtered vector search plus keyword search."""
from dataclasses import dataclass

from sqlalchemy import Text, cast, func, literal_column, select, union_all
from sqlalchemy.dialects.postgresql import TSQUERY

import config
from database.connection import SessionLocal
from rag import embeddings
from database.models import Chunk, Document


def _search_statement(query: str, query_vec, principals: list[str]):
    """Build one SQL statement that searches by meaning and by keywords."""
    # overlap means the chunk's allowed users/groups has at least one value in principals.
    allowed = Document.allowed_principals.overlap(principals)

    # Vector leg: find text whose semantic embedding is nearest to the query embedding.
    dist = Chunk.embedding.cosine_distance(query_vec).label("dist")
    vec_raw = (
        select(Chunk.id, dist)
        .join(Chunk.document)
        .where(allowed)
        .order_by(dist)
        .limit(config.CANDIDATES)
        .cte("vec_raw")
        .prefix_with("MATERIALIZED")
    )
    # "+ 0" forces PostgreSQL to perform a real re-sort after an approximate vector scan.
    vec = select(vec_raw.c.id, func.row_number().over(order_by=vec_raw.c.dist + 0).label("rnk"))

    # Keyword leg: convert the question into an OR query so one matching word is enough.
    plain = func.plainto_tsquery(literal_column("'english'::regconfig"), query)
    tsq = cast(func.replace(cast(plain, Text), "&", "|"), TSQUERY)
    kw_rank = func.ts_rank_cd(Chunk.tsv, tsq)
    kw = (
        select(Chunk.id, func.row_number().over(order_by=kw_rank.desc()).label("rnk"))
        .join(Chunk.document)
        .where(allowed, Chunk.tsv.bool_op("@@")(tsq))
        .order_by(kw_rank.desc())
        .limit(config.CANDIDATES)
    )

    # Reciprocal Rank Fusion combines the two ranked lists by rewarding a chunk at high ranks.
    legs = union_all(vec, select(kw.subquery())).subquery()
    score = func.sum(1.0 / (60 + legs.c.rnk)).label("score")
    fused = (
        select(legs.c.id, score)
        .group_by(legs.c.id)
        .order_by(score.desc())
        .limit(config.RERANK_POOL)
        .subquery()
    )
    return (
        select(
            Chunk.id.label("chunk_id"),
            Chunk.document_id,
            Document.title,
            Document.web_url,
            Chunk.content,
            Chunk.page, 
        )
        .join(fused, fused.c.id == Chunk.id)
        .join(Chunk.document)
        .order_by(fused.c.score.desc())
    )


@dataclass
class Result:
    """Small, readable object returned to API callers for each retrieved chunk."""
    chunk_id: int
    document_id: str
    title: str
    web_url: str | None
    content: str
    page: int | None   
    score: float


def retrieve(query: str, principals: list[str], top_k: int = config.TOP_K) -> list[Result]:
    """Search for relevant chunks; principals is normally a verified user's ID plus group IDs."""
    # Missing text or permissions means no safe search is allowed (fail closed).
    if not query.strip() or not principals:
        return []  # fail closed
    stmt = _search_statement(query, embeddings.embed_query(query), principals)
    with SessionLocal() as session:
        # transaction-local, so the setting doesn't leak to other users of the pooled connection
        session.execute(select(func.set_config("hnsw.iterative_scan", "relaxed_order", True)))
        rows = session.execute(stmt).mappings().all()
    if not rows:
        return []
    scores = embeddings.rerank_scores(query, [f"{r['title']}\n{r['content']}" for r in rows])
    ranked = sorted(zip(rows, scores), key=lambda pair: pair[1], reverse=True)
    return [Result(**row, score=float(score)) for row, score in ranked[:top_k]]
