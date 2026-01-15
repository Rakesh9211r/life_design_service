from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router

app = FastAPI(
    title="Life Design Dashboard API",
    description="Microservice for tracking personal growth activities and providing insights",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1", tags=["API"])

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Life Design Dashboard API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "POST /api/v1/activities": "Log a new activity",
            "GET /api/v1/dashboard/{goal_id}": "Get dashboard for a goal",
            "GET /api/v1/insights/optimization": "Get productivity insights",
            "GET /api/v1/activities": "Get all activities (with optional filters)",
            "GET /health-check": "Service health check"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )