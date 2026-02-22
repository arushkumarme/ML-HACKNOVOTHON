from fastapi import APIRouter
from datetime import datetime
from core.config import settings
from rag.knowledge_base import KnowledgeBase
from rag.faiss_index import FaissIndex

health_router = APIRouter()

@health_router.get("/health")
async def health_check():
    kb = KnowledgeBase()
    fi = FaissIndex.get_instance()
    
    return {
        "status": "ok",
        "model_version": settings.MODEL_VERSION,
        "embedding_model": settings.EMBEDDING_MODEL,
        "gemini_model": settings.GEMINI_MODEL,
        "knowledge_base_chunks": len(kb.get_all_chunks()),
        "faiss_index_ready": fi.index is not None,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
