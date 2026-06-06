from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone

from app.config import settings
from app.database import Base, engine

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Backend Foundation for PromptIQ",
    version="0.1.0",
    debug=settings.DEBUG,
)

# Setup CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Import and include routers
from app.routes import auth, projects, sessions, messages, scores

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(messages.router, prefix="/api/messages", tags=["messages"])
app.include_router(scores.router, prefix="/api/scores", tags=["scores"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "app": settings.APP_NAME,
    }


@app.get("/")
async def root():
    """Root endpoint returning API info."""
    return {
        "app": settings.APP_NAME,
        "version": "0.1.0",
        "description": "Backend Foundation for PromptIQ",
        "endpoints": {
            "health": "/health",
            "auth": "/api/auth",
            "projects": "/api/projects",
            "sessions": "/api/sessions",
            "messages": "/api/messages",
            "scores": "/api/scores",
        },
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
