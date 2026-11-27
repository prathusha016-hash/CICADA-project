"""
Main FastAPI SaaS Application for CICADA.
Runs on port 8000.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.database import engine, Base
from backend.app.api.ingest import router as ingest_router
from backend.app.api.dashboard import router as dashboard_router

# Initialize database schema on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CICADA SaaS AIOps Gateway & Engine",
    description="Privacy-Aware AIOps Observability Suite for Public Sector Infrastructure",
    version="1.0.0"
)

# CORS configuration
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000")
allowed_origins = [orig.strip() for orig in allowed_origins_env.split(",") if orig.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(ingest_router)
app.include_router(dashboard_router)


@app.get("/healthz", tags=["System"])
def health_check():
    return {"status": "ok", "service": "cicada-saas-backend", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
