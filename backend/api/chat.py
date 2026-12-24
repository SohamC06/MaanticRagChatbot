"""HTTP routes for document retrieval and streamed chat answers."""

import json
from dataclasses import asdict
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from rag.retrieval import retrieve
from services.auth_service import current_principals
from services.chat_service import stream_answer

# All routes in this module are grouped together by this FastAPI router.
router = APIRouter()


class Query(BaseModel):
    """The fields shared by both API requests: a question limited to 2,000 characters."""
    question: str = Field(min_length=1, max_length=2000)


class ChatRequest(Query):
    """A chat request can optionally continue an existing conversation."""
    conversation_id: UUID | None = None  # omit to start a new conversation


@router.post("/retrieve")
def retrieve_endpoint(body: Query, principals: list[str] = Depends(current_principals)):
    """Return matching documents directly, without asking the language model to generate an answer."""
    return [asdict(r) for r in retrieve(body.question, principals)]


@router.post("/chat")
def chat_endpoint(body: ChatRequest, principals: list[str] = Depends(current_principals)):
    # Start a new UUID if the caller did not provide a conversation ID.
    events = stream_answer(body.question, str(body.conversation_id or uuid4()), principals)
    # Server-Sent Events let the browser receive answer words while Gemini is still generating.
    return StreamingResponse(
        (f"data: {json.dumps(e)}\n\n" for e in events),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
