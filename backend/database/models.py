"""SQLAlchemy table definitions and indexes used by the document database."""

from pgvector.sqlalchemy import Vector
from sqlalchemy import Computed, ForeignKey, Index, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import ARRAY, TSVECTOR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Shared base class that discovers every SQLAlchemy model below."""
    pass


class Document(Base):
    """One source document, such as a manual page or policy file."""
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(Text, primary_key=True)  # Graph driveItem id
    title: Mapped[str] = mapped_column(Text)
    web_url: Mapped[str | None] = mapped_column(Text)
    # ACL means access control list: only these user/group IDs may view this document.
    allowed_principals: Mapped[list[str]] = mapped_column(  # Entra user/group object ids
        ARRAY(Text), server_default=text("'{}'")
    )
    # A document owns multiple chunks; deleting a document also deletes its chunks.
    chunks: Mapped[list["Chunk"]] = relationship(
        back_populates="document", cascade="all, delete-orphan", passive_deletes=True
    )

    # GIN is an index type optimized for searching PostgreSQL array values such as ACL groups.
    __table_args__ = (Index("documents_acl_idx", "allowed_principals", postgresql_using="gin"),)


class Chunk(Base):
    """One searchable text section belonging to a Document."""
    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"))
    chunk_index: Mapped[int]
    content: Mapped[str] = mapped_column(Text)
    page: Mapped[int | None]
    # A 384-number vector is the semantic representation of this chunk's content.
    embedding: Mapped[list[float]] = mapped_column(Vector(384))
    # PostgreSQL builds this full-text search value automatically whenever content changes.
    tsv: Mapped[str] = mapped_column(
        TSVECTOR, Computed("to_tsvector('english', content)", persisted=True), deferred=True
    )
    document: Mapped[Document] = relationship(back_populates="chunks")

    __table_args__ = (
        # Prevent duplicate chunk positions within the same source document.
        UniqueConstraint("document_id", "chunk_index"),
        # HNSW provides fast approximate nearest-neighbor lookup using cosine similarity.
        Index(
            "chunks_embedding_idx",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
        Index("chunks_tsv_idx", "tsv", postgresql_using="gin"),
    )
