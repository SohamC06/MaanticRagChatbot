
from sqlalchemy import (
    Column,
    Integer,
    Text,
    ForeignKey,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, TSVECTOR
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from backend.database.connection import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Text, primary_key=True)
    title = Column(Text, nullable=False)
    web_url = Column(Text, nullable=True)

    allowed_principals = Column(
        ARRAY(Text),
        nullable=False,
        server_default=text("'{}'::text[]")
    )

    chunks = relationship(
        "Chunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )


class Chunk(Base):
    __tablename__ = "chunks"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chunk_index",
            name="chunks_document_id_chunk_index_key"
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)

    document_id = Column(
        Text,
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False
    )

    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)

    embedding = Column(Vector(384), nullable=False)
    tsv = Column(TSVECTOR, nullable=False)
    page = Column(Integer, nullable=True)

    document = relationship(
        "Document",
        back_populates="chunks"
    )
