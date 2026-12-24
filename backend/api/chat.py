from dataclasses import asdict

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from rag.retrieval import retrieve
from services.auth_service import current_principals

router = APIRouter()


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@router.post("/retrieve")
def retrieve_endpoint(body: Query, principals: list[str] = Depends(current_principals)):
    # plain def: FastAPI runs it in a thread pool, so model inference doesn't block
    return [asdict(r) for r in retrieve(body.question, principals)]
