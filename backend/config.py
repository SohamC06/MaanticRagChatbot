import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/maantic")
EMBED_MODEL = "BAAI/bge-small-en-v1.5"          # 384 dims, 512-token input limit
RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"  # small enough for CPU
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
CANDIDATES = 30   # per search leg
RERANK_POOL = 20  # fused results sent to the reranker
TOP_K = 5         # chunks sent to the LLM
