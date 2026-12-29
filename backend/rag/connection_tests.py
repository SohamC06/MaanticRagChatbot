##db connectivity test
# import psycopg

# DATABASE_URL = (
#     "postgresql://postgres:PSWD@localhost:5432/maantic_rag"
# )

# try:
#     conn = psycopg.connect(DATABASE_URL)

#     print("Successfully connected to PostgreSQL!")

#     cur = conn.cursor()

#     cur.execute("SELECT version();")
#     print("Database version:", cur.fetchone()[0])

#     cur.execute("""
#         SELECT extname, extversion
#         FROM pg_extension
#         WHERE extname = 'vector';
#     """)

#     print("pgvector:", cur.fetchone())

#     cur.close()
#     conn.close()

# except Exception as e:
#     print("Database connection failed:", e)

##sample embedding test
# from langchain_huggingface import HuggingFaceEmbeddings

# # Load the embedding model
# embeddings = HuggingFaceEmbeddings(
#     model_name="BAAI/bge-small-en-v1.5",
#     model_kwargs={"device": "cpu"},
#     encode_kwargs={"normalize_embeddings": True}
# )
# # Sample text
# text = "it is raining cats and dogs."
# # Generate embedding
# vector = embeddings.embed_query(text)
# print("Embedding generated successfully!")
# print("Vector dimensions:", len(vector))
# print("First 5 values:", vector[:6])

##embedding to postgreSQL
import psycopg
from pgvector.psycopg import register_vector
from pgvector import Vector
from langchain_huggingface import HuggingFaceEmbeddings

# 1. Load embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# 2. Sample documents
documents = [
    "Jenny likes to dance and play football.",
    "Our highschool has a good rugby team.",
    "Python is a popular programming language for machine learning."
]

# 3. Generate document embeddings
vectors = embeddings.embed_documents(documents)

print("Generated", len(vectors), "embeddings")
print("Dimensions:", len(vectors[0]))

# 4. Connect to PostgreSQL
conn = psycopg.connect(
    host="localhost",
    dbname="maantic_rag",
    user="postgres",
    password="PSWD",
    port=5432
)

# Register pgvector support with Psycopg
register_vector(conn)

cur = conn.cursor()

# 5. Create a table
cur.execute("""
    CREATE TABLE IF NOT EXISTS embedding_test (
        id SERIAL PRIMARY KEY,
        content TEXT,
        embedding VECTOR(384)
    );
""")

# 6. Insert documents and their embeddings
for document, vector in zip(documents, vectors):
    cur.execute(
        """
        INSERT INTO embedding_test (content, embedding)
        VALUES (%s, %s);
        """,
        (document, Vector(vector))
    )

conn.commit()

print("Documents and embeddings stored successfully!")

# 7. Search using a query
query = "What is Jenny good at?"

query_vector = embeddings.embed_query(query)

cur.execute(
    """
    SELECT
        content,
        1 - (embedding <=> %s) AS similarity
    FROM embedding_test
    ORDER BY embedding <=> %s
    LIMIT 3;
    """,
    (Vector(query_vector), Vector(query_vector))
)

results = cur.fetchall()

print("\nSearch results:")

for content, similarity in results:
    print(f"\nContent: {content}")
    print(f"Similarity: {similarity:.4f}")

cur.close()
conn.close()