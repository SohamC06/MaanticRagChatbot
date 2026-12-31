
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"
model = SentenceTransformer(
    MODEL_NAME,
    device="cpu"
)
def generate_embeddings(chunks):
    texts = [chunk.page_content for chunk in chunks]
    embeddings = model.encode( texts, normalize_embeddings=True)
    return embeddings


def generate_query_embedding(query):
    query = ("Represent this sentence for searching relevant passages: " + query)
    embedding = model.encode(query,normalize_embeddings=True)
    return embedding
