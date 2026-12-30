import os

# load_dotenv() reads a local .env file, if present, into process environment variables.
from dotenv import load_dotenv

load_dotenv()

# DATABASE_URL tells SQLAlchemy where PostgreSQL is running and what database to use.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/maantic")
# The embedding model converts text into numeric vectors. This model produces 384 numbers per chunk.
EMBED_MODEL = "BAAI/bge-small-en-v1.5"          # 384 dims, 512-token input limit
# The reranker gives the final, more accurate relevance score to candidate text passages.
RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"  # small enough for CPU
# BGE embedding models work better when search queries include a short instruction.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
CANDIDATES = 30   # Maximum candidates kept by each individual search method.
RERANK_POOL = 20  # Highest-ranked candidates combined by the two search methods.
TOP_K = 10         # Final chunks sent to the language model as source context.

# GEMINI_MODEL selects which Google Gemini model answers chat questions.
# The API key itself is read separately from GEMINI_API_KEY by the Gemini library.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
# Limit how much recent conversation is sent to Gemini; 6 means about 3 earlier question/answer pairs.
HISTORY_MESSAGES = 6
