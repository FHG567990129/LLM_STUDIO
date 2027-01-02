from fastapi import FastAPI

from app.api.routes.auth import router as auth_router
from app.db.database import create_tables
from app.api.routes.api_keys import router as api_keys_router

from app.api.routes.llm import router as llm_router

app = FastAPI(
    title="LLM Studio API",
    description="Multi-provider LLM platform with user authentication.",
    version="1.0.0",
)

@app.on_event("startup")
def startup_event():
    create_tables()

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"],
)

app.include_router(
    api_keys_router,
    prefix="/api/v1/api-keys",
    tags=["API Keys"],
)

app.include_router(
    llm_router,
    prefix="/api/v1/llm",
    tags=["LLM Generation"],
)

@app.get("/")
def root():
    return {
        "message": "Welcome to LLM Studio API",
        "status": "running",
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
