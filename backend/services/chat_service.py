"""Turn LangGraph's streamed chat output into the small event format used by the HTTP API."""
import re

import logging
from collections.abc import Iterator

from langchain_core.messages import HumanMessage

from rag.pipeline import chat_graph

log = logging.getLogger(__name__)


def stream_answer(question: str, conversation_id: str, principals: list[str]) -> Iterator[dict]:
    """Yield start, answer-token, done, or error events for a frontend or terminal client."""
    # Announce the conversation before starting work, even if generation fails afterward.
    yield {"type": "start", "conversation_id": conversation_id}
    answer = ""
    run = {"configurable": {"thread_id": conversation_id}}
    try:
        stream = chat_graph.stream(
            {"messages": [HumanMessage(question)], "principals": principals},
            config=run,
            stream_mode="messages",
        )
        for message, metadata in stream:
            if metadata.get("langgraph_node") == "generate" and message.text:
                answer += message.text
                yield {"type": "token", "text": str(message.text)}
        # list only the sources the answer cites
        cited = {int(n) for group in re.findall(r"\[([\d,\s]+)\]", answer) for n in re.findall(r"\d+", group)}
        sources = chat_graph.get_state(run).values.get("sources", [])
        yield {"type": "sources", "sources": [s for s in sources if s["id"] in cited]}
    except Exception:
        log.exception("Chat failed")
        yield {"type": "error", "message": "Could not generate an answer. Please try again."}
        return
    yield {"type": "done"}
