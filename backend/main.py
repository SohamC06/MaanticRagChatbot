"""FastAPI application entry point for the Maantic chatbot."""

from fastapi import FastAPI
from api.chat import router as chat_router
from fastapi.middleware.cors import CORSMiddleware

# Create the web application and register every route in api/chat.py.
app = FastAPI(title="Maantic Chatbot API")
app.include_router(chat_router)

# CORS allows browser code hosted by Vite on localhost:5173 to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    """Return a simple confirmation that the API process is running."""
    return {
        "message": "Welcome to Maantic Chatbot API",
        "status": "running"
    }

@app.get("/api/health")
def health():
    """Used by monitoring tools to check whether the API is available."""
    return {"status": "healthy"}