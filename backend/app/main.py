from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base, create_tables
from .routes import auth, analysis
from .config import get_settings
import os

settings = get_settings()

# Create necessary directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)

# Create database tables
create_tables()

app = FastAPI(
    title="Presentation Analyzer API",
    description="AI-powered presentation analysis system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(analysis.router)

@app.get("/")
async def root():
    return {
        "message": "Presentation Analyzer API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "sqlite"}

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    print("🚀 Application starting up...")
    print(f"📁 Upload directory: {settings.UPLOAD_DIR}")
    print(f"📄 Reports directory: {settings.REPORTS_DIR}")
    print(f"💾 Database: SQLite")
    print("✅ Ready to accept requests!")