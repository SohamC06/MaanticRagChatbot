import fastapi
import sqlalchemy
import psycopg

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_postgres import PGVectorStore

print("All core imports successful.")

from langchain_huggingface import HuggingFaceEmbeddings

model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

vector = model.embed_query("What is the company's sales performance?")
print(len(vector)) #pytorch and python 3.13 compatibilty