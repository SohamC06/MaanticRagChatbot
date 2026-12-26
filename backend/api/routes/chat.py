
import json
from uuid import UUID, uuid4
from dataclasses import asdict

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from backend.rag.retrieval import retrieve
from backend.services.chat_service import stream_answer


router = APIRouter(prefix="/api", tags=["Chat"])


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class ChatRequest(Query):
    conversation_id: UUID | None = None


# Temporary document-access tag for integration testing.
DEFAULT_PRINCIPALS = ["sales"]


@router.post("/retrieve")
def retrieve_endpoint(body: Query):
    results = retrieve(body.question, DEFAULT_PRINCIPALS)
    return [asdict(result) for result in results]


@router.post("/chat")
def chat_endpoint(body: ChatRequest):
    conversation_id = str(body.conversation_id or uuid4())

    events = stream_answer(
        body.question,
        conversation_id,
        DEFAULT_PRINCIPALS
    )

    return StreamingResponse(
        (
            f"data: {json.dumps(event)}\n\n"
            for event in events
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
