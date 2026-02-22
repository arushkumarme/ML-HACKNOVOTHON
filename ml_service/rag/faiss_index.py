import os
import numpy as np
import faiss
from core.config import settings
from core.logger import get_logger
from rag.embedder import Embedder

logger = get_logger(__name__)

class FaissIndex:
    _instance = None

    def __init__(self):
        self.index = None
        self.chunks = []
        self.embedder = Embedder.get_instance()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def build_index(self, chunks: list[dict]):
        if not chunks:
            logger.warning("No chunks provided to build FAISS index.")
            return

        self.chunks = chunks
        texts = [chunk.get('content', '') for chunk in chunks]
        
        logger.info(f"Building FAISS index with {len(texts)} chunks...")
        embeddings = self.embedder.embed_batch(texts)
        
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        
        # Save to disk
        os.makedirs(os.path.dirname(settings.FAISS_INDEX_PATH), exist_ok=True)
        faiss.write_index(self.index, settings.FAISS_INDEX_PATH)
        logger.info(f"FAISS index saved to {settings.FAISS_INDEX_PATH} (dim={dimension})")

    def load_index(self, chunks: list[dict]):
        self.chunks = chunks
        if os.path.exists(settings.FAISS_INDEX_PATH):
            try:
                self.index = faiss.read_index(settings.FAISS_INDEX_PATH)
                logger.info(f"FAISS index loaded from {settings.FAISS_INDEX_PATH}")
            except Exception as e:
                logger.error(f"Failed to load FAISS index: {e}", exc_info=True)
                self.build_index(chunks)
        else:
            logger.info(f"FAISS index not found at {settings.FAISS_INDEX_PATH}. Building...")
            self.build_index(chunks)

    def search(self, query_embedding: np.ndarray, top_k: int) -> list[dict]:
        if not self.index or len(self.chunks) == 0:
            logger.warning("FAISS index not initialized or empty during search.")
            return []
            
        # Reshape query embedding for FAISS
        query_vector = np.array([query_embedding]).astype('float32')
        
        # Ensure k does not exceed number of items
        k = min(top_k, len(self.chunks))
        if k <= 0:
            return []
            
        try:
            distances, indices = self.index.search(query_vector, k)
            
            results = []
            for i, idx in enumerate(indices[0]):
                if idx != -1 and idx < len(self.chunks): # Valid index
                    chunk = self.chunks[idx].copy()
                    # Lower distance is better in L2
                    chunk['score'] = float(1.0 / (1.0 + distances[0][i]))
                    results.append(chunk)
                    
            return results
        except Exception as e:
            logger.error(f"FAISS search failed: {e}", exc_info=True)
            return []
