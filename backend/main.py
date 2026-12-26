from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from backend.database.connection import engine
from backend.api.routes.admin import router as admin_router
from backend.api.routes.auth import router as auth_router
from backend.api.routes.chat import router as chat_router

app = FastAPI(title="Maantic Chatbot API")
app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(chat_router)

# Allow the React development server to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Welcome to Maantic Chatbot API",
        "status": "running"
    }

@app.get("/api/health")
def health():
    return {"status": "healthy"}

@app.get("/api/db-test")
def db_test():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"status": "connected", "database": "Supabase"}

    except Exception as e:
        return {"status": "error", "message": str(e)}