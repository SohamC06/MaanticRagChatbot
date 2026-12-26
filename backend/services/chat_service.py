"""Turn LangGraph's streamed chat output into the small event format used by the HTTP API."""

import logging
from collections.abc import Iterator

from langchain_core.messages import HumanMessage

from backend.rag.pipeline import chat_graph

log = logging.getLogger(__name__)


def stream_answer(question: str, conversation_id: str, principals: list[str]) -> Iterator[dict]:
    """Yield start, answer-token, done, or error events for a frontend or terminal client."""
    # Announce the conversation before starting work, even if generation fails afterward.
    yield {"type": "start", "conversation_id": conversation_id}
    try:
        # LangGraph receives the latest question and the caller's permissions.
        stream = chat_graph.stream(
            {"messages": [HumanMessage(question)], "principals": principals},
            # thread_id is the conversation key that LangGraph uses to find and append prior messages.
            config={"configurable": {"thread_id": conversation_id}},
            stream_mode="messages",
        )
        for message, metadata in stream:
            # skip the rewrite step, whose output is not part of the answer
            if metadata.get("langgraph_node") == "generate" and message.text:
                yield {"type": "token", "text": str(message.text)}
    except Exception:
        log.exception("Chat failed")
        yield {"type": "error", "message": "Could not generate an answer. Please try again."}
        return
    yield {"type": "done"}
