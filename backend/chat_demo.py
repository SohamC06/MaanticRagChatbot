"""Chat in the terminal and show the saved state after each turn."""
from uuid import uuid4

from rag.pipeline import chat_graph
from services.chat_service import stream_answer

conversation_id = str(uuid4())

while question := input("\nYou: ").strip():
    print("Bot: ", end="")
    for event in stream_answer(question, conversation_id, ["sales"]):
        if event["type"] == "token":
            print(event["text"], end="", flush=True)
        elif event["type"] == "error":
            print(event["message"])
    print()

    state = chat_graph.get_state({"configurable": {"thread_id": conversation_id}}).values
    print(f"\n  [searched for: {state.get('question')}]")
    print(f"  [saved messages: {len(state.get('messages', []))}]")
    for m in state.get("messages", []):
        print(f"    {m.type}: {m.text}")