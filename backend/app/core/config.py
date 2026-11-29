from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env", extra="ignore"
    )

    app_name: str = "Springboard AI"
    app_version: str = "0.1.0"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    backend_base_url: str = "http://127.0.0.1:8000"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_default_model: str = "qwen2.5:3b"
    ollama_fallback_model: str = "qwen2.5:0.5b"
    ollama_timeout: float = 120
    ollama_context_window: int = 2048
    default_temperature: float = 0.7
    default_max_tokens: int = 512
    max_history_messages: int = 100
    max_message_chars: int = 20000
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
