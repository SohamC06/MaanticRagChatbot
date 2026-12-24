"""Load sample data and run a query:  python seed_demo.py"""
from rag import embeddings
from database.connection import SessionLocal, init_db
from database.models import Chunk, Document
from rag.retrieval import retrieve

# Each tuple contains: document ID, display title, allowed roles, and searchable text.
DOCS = [
    ("demo-1", "Pricing guide", ["sales"], "Annual subscriptions get a 15 percent discount over monthly billing."),
    ("demo-2", "Support policy", ["sales", "support"], "Priority support replies to critical tickets within four hours."),
    ("demo-3", "Salary bands", ["hr"], "Salary bands are reviewed every April by the HR team."),
]

# Create PostgreSQL tables and the pgvector extension before inserting documents.
init_db()
# Convert all sample passage strings into vector embeddings with the same model used at search time.
vectors = embeddings.embed_passages([d[3] for d in DOCS])
with SessionLocal.begin() as session:
    for (doc_id, title, acl, content), vector in zip(DOCS, vectors):
        # Delete and replace an existing demo document when this script is run more than once.
        if old := session.get(Document, doc_id):
            session.delete(old)
            session.flush()
        # One chunk stores the text plus its vector; the relationship also attaches it to the document.
        chunk = Chunk(chunk_index=0, content=content, embedding=vector)
        session.add(Document(id=doc_id, title=title, allowed_principals=acl, chunks=[chunk]))

# Run one example search to verify that access filtering and retrieval are working.
for r in retrieve("Do we offer a discount for yearly plans?", ["sales"]):
    print(f"{r.score:7.2f}  {r.title}: {r.content}")
