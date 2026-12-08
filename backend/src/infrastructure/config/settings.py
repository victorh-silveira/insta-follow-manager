"""Configuração da aplicação por variáveis de ambiente."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações de execução do backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    instagram_gateway: Literal["mock", "instagrapi"] = "mock"
    database_url: str = "sqlite:///./data/insta_manager.db"
    cors_origins: str = "http://localhost:3000"
    cors_origin_regex: str = (
        r"^https?://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+"
        r"|172\.(1[6-9]|2\d|3[0-1])\.\d+\.\d+)(:\d+)?$"
    )
    log_level: str = "INFO"
    log_format: Literal["json", "console"] = "json"

    ig_username: str = ""
    ig_password: str = ""
    ig_session_path: str = "./data/session.json"

    @property
    def sqlite_path(self) -> str:
        """Extrai o caminho de uma URL sqlite:///."""
        prefix = "sqlite:///"
        if self.database_url.startswith(prefix):
            return self.database_url[len(prefix) :]
        return self.database_url

    @property
    def cors_origin_list(self) -> list[str]:
        """Separa as origens CORS delimitadas por vírgula."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Reutiliza as configurações já carregadas."""
    return Settings()
