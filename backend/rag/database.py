
import psycopg
from pgvector.psycopg import register_vector 
from pgvector import Vector
import hashlib
from pathlib import PurePosixPath
import os
from dotenv import load_dotenv

load_dotenv()

## local 
# DB_CONFIG = {
#     "dbname": "maantic_rag",
#     "user": "postgres",
#     "password": "root1234",
#     "host": "localhost",
#     "port": 5432
# }

##neon
DATABASE_URL = os.getenv("DATABASE_URL")
def get_connection():
    conn = psycopg.connect(DATABASE_URL)
    register_vector(conn)
    return conn

# def get_connection():
#     conn = psycopg.connect(**DB_CONFIG)
#     register_vector(conn)
#     return conn


# def store_embeddings(chunks, embeddings):
#     conn = get_connection()
#     try:
#         with conn.cursor() as cur:
#             for chunk, embedding in zip(chunks, embeddings):
#                 cur.execute(
#                     """
#                     INSERT INTO document_chunks
#                     (content, source, page, chunk_index, embedding)
#                     VALUES (%s, %s, %s, %s, %s)
#                     """,
#                     (chunk.page_content,chunk.metadata.get("source"),chunk.metadata.get("page"),
#                         chunk.metadata.get("chunk_index"),Vector(embedding.tolist())
#                     )
#                 )
#         conn.commit()
#         print(f"Stored {len(chunks)} chunks successfully.")

#     except Exception:
#         conn.rollback()
#         raise

#     finally:
#         conn.close()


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

                filename = PurePosixPath(
                    source.replace("\\", "/")
                ).name

                # Temporary content hash based on extracted chunks
                document_text = "".join(
                    chunk.page_content for chunk, _ in items
                )

                content_hash = hashlib.sha256(
                    document_text.encode("utf-8")
                ).hexdigest()

                # Insert or update document
                cur.execute(
                    """
                    INSERT INTO documents
                        (filename, source_path, content_hash)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (source_path)
                    DO UPDATE SET
                        filename = EXCLUDED.filename,
                        content_hash = EXCLUDED.content_hash,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING id;
                    """,
                    (filename, source, content_hash)
                )

                document_id = cur.fetchone()[0]

                # Remove previous chunks for this document
                cur.execute(
                    """
                    DELETE FROM document_chunks
                    WHERE document_id = %s;
                    """,
                    (document_id,)
                )

                # Insert new chunks
                for chunk, embedding in items:

                    cur.execute(
                        """
                        INSERT INTO document_chunks
                            (document_id, content, page,
                             chunk_index, embedding)
                        VALUES (%s, %s, %s, %s, %s);
                        """,
                        (
                            document_id,
                            chunk.page_content,
                            chunk.metadata.get("page"),
                            chunk.metadata["chunk_index"],
                            Vector(embedding.tolist())
                        )
                    )

        conn.commit()
        print("Documents and embeddings stored successfully.")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

# def similarity_search(query_embedding, limit=5):
#     conn = get_connection()
#     try:
#         with conn.cursor() as cur:
#             cur.execute(
#                 """
#                 SELECT
#                     content,
#                     source,
#                     page,
#                     chunk_index,
#                     1 - (embedding <=> %s) AS similarity
#                 FROM document_chunks
#                 WHERE embedding IS NOT NULL
#                 ORDER BY embedding <=> %s
#                 LIMIT %s
#                 """,
#                 (Vector(query_embedding.tolist()), Vector(query_embedding.tolist()),limit)
#             )
#             results = cur.fetchall()
#         return results

#     finally:
#         conn.close()

def similarity_search(query_embedding, limit=3):

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            query_vector = Vector(query_embedding.tolist())

            cur.execute(
                """
                SELECT
                    dc.content,
                    d.filename,
                    dc.page,
                    dc.chunk_index,
                    1 - (dc.embedding <=> %s) AS similarity

                FROM document_chunks dc

                JOIN documents d
                    ON dc.document_id = d.id

                WHERE dc.embedding IS NOT NULL

                ORDER BY dc.embedding <=> %s

                LIMIT %s;
                """,
                (query_vector, query_vector, limit)
            )

            results = cur.fetchall()

        return results

    finally:
        conn.close()