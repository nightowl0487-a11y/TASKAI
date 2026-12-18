"""
AI Task Manager — FastAPI Backend
Main application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from app.database import init_db
from app.routers import tasks, chatbot, stats, history

load_dotenv()

# FRONTEND_URL can be a comma-separated list of allowed origins, or "*" for all
_frontend_env = os.getenv("FRONTEND_URL", "http://localhost:3000")
if _frontend_env == "*":
    ALLOW_ORIGINS = ["*"]
else:
    ALLOW_ORIGINS = list({
        url.strip() for url in _frontend_env.split(",")
    } | {"http://localhost:3000", "http://127.0.0.1:3000"})

def validate_deployment_mode() -> None:
    """Refuse production startup while this shared-user demo has no API auth."""
    app_env = os.getenv("APP_ENV", "development").strip().lower()
    allow_insecure_demo = os.getenv("ALLOW_INSECURE_DEMO_IN_PRODUCTION", "false").strip().lower() == "true"
    if app_env == "production" and not allow_insecure_demo:
        raise RuntimeError(
            "Unsafe production configuration: TASKAI currently has no server-side "
            "authentication or tenant isolation. Use APP_ENV=development for local/demo "
            "use, or explicitly set ALLOW_INSECURE_DEMO_IN_PRODUCTION=true only for "
            "an isolated, non-confidential portfolio demo."
        )


app = FastAPI(
    title="AI Task Manager API",
    description="Backend API for the AI-powered Task Manager by Zohair Azmat",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow frontend(s)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOW_ORIGINS,
    allow_credentials=ALLOW_ORIGINS != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(tasks.router, prefix="/api")
app.include_router(chatbot.router, prefix="/api")
app.include_router(stats.router, prefix="/api")
app.include_router(history.router, prefix="/api")


@app.on_event("startup")
async def on_startup():
    """Initialize the database on startup after validating deployment safety."""
    validate_deployment_mode()
    init_db()
    print("Database initialized")
    print("AI Task Manager API running")
    port = os.getenv("PORT", "8000")
    print(f"Docs: http://0.0.0.0:{port}/docs")


@app.get("/")
def root():
    return {
        "name": "AI Task Manager API",
        "version": "1.0.0",
        "author": "Zohair Azmat",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
