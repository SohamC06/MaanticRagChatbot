"""Mirror the SharePoint library into the database. Run from backend/:

    python -m workers.sync_worker          # new, changed and deleted files only
    python -m workers.sync_worker --force  # re-ingest everything (e.g. after changing chunk size)
"""
import io
import sys

import docx
from docx.table import Table
from langchain_core.documents import Document as Page
from pypdf import PdfReader
from sqlalchemy import Column, Text

from database.connection import Base, SessionLocal, engine
from database.models import Chunk, Document
from rag.embeddings import embed_passages
from rag.split import split_documents
from services.sharepoint_service import SUPPORTED, SharePoint, SharePointError

PRINCIPALS = ["sales"]


class SyncedFile(Base):
    """What was ingested from SharePoint, and which version."""

    __tablename__ = "sharepoint_files"

    document_id = Column(Text, primary_key=True)
    version = Column(Text, nullable=False)


def extract_pages(name: str, data: bytes) -> list[Page]:
    if name.lower().endswith(".pdf"):
        texts = [(number, page.extract_text() or "") for number, page in enumerate(PdfReader(io.BytesIO(data)).pages, 1)]
    else:  # Word files have no fixed page numbers
        blocks = []
        for block in docx.Document(io.BytesIO(data)).iter_inner_content():
            if isinstance(block, Table):
                blocks += [" | ".join(cell.text for cell in row.cells) for row in block.rows]
            else:
                blocks.append(block.text)
        texts = [(None, "\n".join(blocks))]
    return [
        Page(page_content=text.replace("\x00", ""), metadata={"source": name, "page": number})
        for number, text in texts
        if text.strip()
    ]


def save(file: dict, pages: list[Page]) -> int:
    chunks = split_documents(pages) if pages else []
    vectors = embed_passages([c.page_content for c in chunks]) if chunks else []
    with SessionLocal.begin() as session:  # all or nothing for each file
        remove(session, file["id"])
        if chunks:
            document = Document(
                id=file["id"], title=file["name"], web_url=file.get("webUrl"), allowed_principals=PRINCIPALS
            )
            document.chunks = [
                Chunk(chunk_index=i, content=c.page_content, embedding=v, page=c.metadata["page"])
                for i, (c, v) in enumerate(zip(chunks, vectors))
            ]
            session.add(document)
        session.add(SyncedFile(document_id=file["id"], version=file["eTag"]))
    return len(chunks)


def remove(session, document_id: str) -> None:
    for model in (Document, SyncedFile):
        if row := session.get(model, document_id):
            session.delete(row)
    session.flush()


def sync(force: bool = False) -> int:
    """Returns the number of files that failed."""
    sharepoint = SharePoint()
    drive_id = sharepoint.drive_id()
    # list everything first: if this fails, nothing is deleted
    files = {f["id"]: f for f in sharepoint.list_files(drive_id) if f["name"].lower().endswith(SUPPORTED)}

    SyncedFile.__table__.create(engine, checkfirst=True)
    with SessionLocal() as session:
        known = {row.document_id: row.version for row in session.query(SyncedFile)}

    failed = unchanged = 0
    for file_id, file in files.items():
        if not force and known.get(file_id) == file["eTag"]:
            unchanged += 1
            continue
        try:
            count = save(file, extract_pages(file["name"], sharepoint.download(drive_id, file_id)))
        except Exception as error:  # keep going; this file is retried next run
            failed += 1
            print(f"FAILED   {file['path']}: {error}")
            continue
        action = "updated" if file_id in known else "added"
        print(f"{action:8} {file['path']} ({count} chunks)" if count else f"NO TEXT  {file['path']} (scanned or empty)")

    deleted = known.keys() - files.keys()
    for document_id in deleted:
        with SessionLocal.begin() as session:
            remove(session, document_id)
    print(f"\n{len(deleted)} removed, {unchanged} unchanged, {failed} failed")
    return failed


if __name__ == "__main__":
    try:
        sys.exit(1 if sync(force="--force" in sys.argv) else 0)
    except SharePointError as error:
        sys.exit(str(error))
