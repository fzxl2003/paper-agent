from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Paper Agent"

    # Runtime
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    web_host: str = "0.0.0.0"
    web_port: int = 8501
    api_base_url: str = "http://localhost:8000"

    # Storage
    sqlite_url: str = "sqlite:///./data/config_chat/paper_agent.db"
    library_dir: Path = Path("data/library")
    config_chat_dir: Path = Path("data/config_chat")
    vector_db_dir: Path = Path("data/library/vectordb")

    # Parsing / chunking / vectorization
    chunk_size: int = 1200
    chunk_overlap: int = 200

    # LLM compatibility (OpenAI-format)
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str = ""
    llm_timeout: int = 120


settings = Settings()
