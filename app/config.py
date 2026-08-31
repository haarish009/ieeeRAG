from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql://rag:rag@localhost:5432/ragdb"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_dim: int = 384
    chunk_size: int = 1000
    chunk_overlap: int = 150
    pdf_dir: str = "data/pdfs"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    ollama_timeout_seconds: float = 120.0

    # extra="ignore": .env is shared with docker-compose's own var substitution
    # (DB_PORT/OLLAMA_PORT/API_PORT for host port overrides), which aren't
    # app settings and shouldn't fail Settings validation.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
