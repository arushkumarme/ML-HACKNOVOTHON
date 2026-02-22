from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from contextlib import asynccontextmanager
import uvicorn

from core.config import settings
from core.logger import get_logger
from rag.knowledge_base import KnowledgeBase
from rag.faiss_index import FaissIndex
from rag.embedder import Embedder

from routes.analyze_router import analyze_router
from routes.panel_router import panel_router
from routes.health_router import health_router

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing ML Service...")
    
    # a. Load knowledge base
    kb = KnowledgeBase()
    chunks = kb.get_all_chunks()
    
    # b. Build or load FAISS index
    fi = FaissIndex.get_instance()
    fi.load_index(chunks)
    
    # c. Warm up embedding model
    emb = Embedder.get_instance()
    _ = emb.embed("warmup query test")
    
    logger.info(f"ML Service ready on port {settings.ML_SERVICE_PORT}")
    
    yield
    # Shutdown
    logger.info("Shutting down ML Service...")


app = FastAPI(
    title="Medical Report Intelligence System ML Service",
    version=settings.MODEL_VERSION,
    description="ML service providing clinical reasoning, RAG, and Second Opinion panels.",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Completed request: {request.method} {request.url} - Status: {response.status_code}")
    return response

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"message": "An internal error occurred. Please try again later.", "detail": str(exc)}
    )

app.include_router(analyze_router, prefix="")
app.include_router(health_router, prefix="")
app.include_router(panel_router, prefix="/api")

if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.ML_SERVICE_HOST, port=settings.ML_SERVICE_PORT, reload=True)
