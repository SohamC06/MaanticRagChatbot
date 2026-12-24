"""Chat in the terminal, no server needed:  python chat_demo.py  (empty line quits)"""
from uuid import uuid4

from services.chat_service import stream_answer

# One UUID represents this terminal conversation, so LangGraph keeps its message history together.
conversation_id = str(uuid4())

# An assignment expression in while lets us read input and stop when the user presses Enter on an empty line.
while question := input("\nYou: ").strip():
    print("Bot: ", end="")
    # The chat service is a generator, so events arrive and can be printed as soon as they are produced.
    for event in stream_answer(question, conversation_id, ["sales"]):
        if event["type"] == "token":
            print(event["text"], end="", flush=True)
        elif event["type"] == "error":
            print(event["message"])
    print()
