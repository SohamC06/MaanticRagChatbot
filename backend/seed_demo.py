"""Load sample data and run a query:  python seed_demo.py"""
from rag import embeddings
from database.connection import SessionLocal, init_db
from database.models import Chunk, Document
from rag.retrieval import retrieve

DOCS = [
    ("demo-1", "Pricing guide", ["sales"], "Annual subscriptions get a 15 percent discount over monthly billing."),
    ("demo-2", "Support policy", ["sales", "support"], "Priority support replies to critical tickets within four hours."),
    ("demo-3", "Salary bands", ["hr"], "Salary bands are reviewed every April by the HR team."),
]

init_db()
vectors = embeddings.embed_passages([d[3] for d in DOCS])
with SessionLocal.begin() as session:
    for (doc_id, title, acl, content), vector in zip(DOCS, vectors):
        if old := session.get(Document, doc_id):
            session.delete(old)
            session.flush()
        chunk = Chunk(chunk_index=0, content=content, embedding=vector)
        session.add(Document(id=doc_id, title=title, allowed_principals=acl, chunks=[chunk]))

for r in retrieve("Do we offer a discount for yearly plans?", ["sales"]):
    print(f"{r.score:7.2f}  {r.title}: {r.content}")
