import os
import uuid
import psycopg

from pathlib import Path
from dotenv import load_dotenv
from pgvector import Vector
from pgvector.psycopg import register_vector

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

def get_connection():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is not configured.")

    conn = psycopg.connect(
        # psycopg does not understand the SQLAlchemy "+psycopg" suffix
        DATABASE_URL.replace("postgresql+psycopg://", "postgresql://", 1),
        prepare_threshold=None
    )

    register_vector(conn)

    return conn


def store_embeddings(chunks, embeddings):

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Group chunks by source PDF
            grouped_chunks = {}

            for chunk, embedding in zip(chunks, embeddings):
                source = chunk.metadata["source"]

                grouped_chunks.setdefault(source, []).append(
                    (chunk, embedding)
                )

            for source, items in grouped_chunks.items():

                # Generate a stable ID for each document.
                # Re-ingesting the same source produces the same ID.
                document_id = str(
                    uuid.uuid5(uuid.NAMESPACE_URL, source)
                )

                # Extract document title
                title = source.replace("\\", "/").split("/")[-1]

                # Insert or update document metadata
                cur.execute(
                    """
                    INSERT INTO documents
                        (id, title, web_url, allowed_principals)
                    VALUES (%s, %s, %s, %s)

                    ON CONFLICT (id)
                    DO UPDATE SET
                        title = EXCLUDED.title;
                    """,
                    (
                        document_id,
                        title,
                        None,
                        ["sales"]
                    )
                )

                # Remove old chunks before inserting updated ones
                cur.execute(
                    """
                    DELETE FROM chunks
                    WHERE document_id = %s;
                    """,
                    (document_id,)
                )

                # Insert new chunks
                for chunk, embedding in items:

                    cur.execute(
                        """
                        INSERT INTO chunks
                            (document_id, chunk_index, content,
                             embedding, page)
                        VALUES (%s, %s, %s, %s, %s);
                        """,
                        (
                            document_id,
                            chunk.metadata["chunk_index"],
                            chunk.page_content,
                            Vector(embedding.tolist()),
                            chunk.metadata.get("page")
                        )
                    )

        conn.commit()

        print(
            f"Successfully stored {len(grouped_chunks)} documents "
            f"and {len(chunks)} chunks."
        )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def similarity_search(query_embedding, limit=3):

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            query_vector = Vector(query_embedding.tolist())

            cur.execute(
                """
                SELECT
                    c.content,
                    d.title,
                    d.web_url,
                    c.page,
                    c.chunk_index,
                    1 - (c.embedding <=> %s) AS similarity

                FROM chunks c

                JOIN documents d
                    ON c.document_id = d.id

                WHERE c.embedding IS NOT NULL

                ORDER BY c.embedding <=> %s

                LIMIT %s;
                """,
                (query_vector, query_vector, limit)
            )

            results = cur.fetchall()

        return results

    finally:
        conn.close()
