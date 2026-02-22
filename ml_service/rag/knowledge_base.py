import json
import os
from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

class KnowledgeBase:
    def __init__(self):
        self.chunks = []
        self._load()

    def _load(self):
        try:
            if not os.path.exists(settings.KNOWLEDGE_BASE_PATH):
                logger.warning(f"Knowledge base file not found at {settings.KNOWLEDGE_BASE_PATH}")
                return
            with open(settings.KNOWLEDGE_BASE_PATH, 'r') as f:
                self.chunks = json.load(f)
            logger.info(f"Loaded {len(self.chunks)} knowledge chunks from {settings.KNOWLEDGE_BASE_PATH}")
        except Exception as e:
            logger.error(f"Failed to load knowledge base: {e}", exc_info=True)

    def get_all_chunks(self) -> list[dict]:
        return self.chunks
