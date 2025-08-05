from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn

from .config import settings
from .database import engine
from .models import Base
from .routers import auth, leagues, matches, rankings, payments, notifications, courts

# Create tables on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    pass

# Create FastAPI app
app = FastAPI(
    title="Urban Tennis League API",
    description="A comprehensive tennis league management platform",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(leagues.router)
app.include_router(matches.router)
app.include_router(rankings.router)
app.include_router(payments.router)
app.include_router(notifications.router)
app.include_router(courts.router)

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy", "environment": settings.environment}

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Urban Tennis League API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
