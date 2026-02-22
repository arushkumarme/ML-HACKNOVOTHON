from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GEMINI_API_KEY: str
    PUBMED_API_KEY: str = ""
    PUBMED_BASE_URL: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    ML_SERVICE_HOST: str = "0.0.0.0"
    ML_SERVICE_PORT: int = 8001
    CONFIDENCE_THRESHOLD: int = 70
    DOCTOR_REVIEW_THRESHOLD: int = 70
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    GEMINI_MODEL: str = "gemini-1.5-flash"
    GEMINI_TEMPERATURE: float = 0.3
    GEMINI_MAX_TOKENS: int = 2500
    PANEL_FALLBACK_ENABLED: bool = True
    PANEL_TIMEOUT_SECONDS: int = 12
    FAISS_INDEX_PATH: str = "data/faiss_index.bin"
    KNOWLEDGE_BASE_PATH: str = "data/knowledge_base.json"
    LOG_LEVEL: str = "INFO"
    MODEL_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
