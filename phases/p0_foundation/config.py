from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from phases.p0_foundation.paths import PROJECT_ROOT


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(
            PROJECT_ROOT / ".env",
            PROJECT_ROOT / "backend" / ".env",
        ),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM
    llm_provider: str = "openai"
    openai_api_key: str | None = None
    groq_api_key: str | None = None
    llm_model: str = "gpt-4o-mini"
    llm_max_tokens: int = 1024
    llm_timeout_seconds: int = 30

    # Data
    database_url: str = "sqlite:///./data/restaurants.db"
    hf_dataset_name: str = "ManikaSaini/zomato-restaurant-recommendation"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173"

    # Optional
    redis_url: str | None = None
    log_level: str = "INFO"

    app_name: str = "Zomato AI Restaurant Recommendations"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_database_url(self) -> str:
        """Resolve SQLite paths relative to project root."""
        url = self.database_url
        if url.startswith("sqlite:///./"):
            rel = url.removeprefix("sqlite:///./")
            abs_path = (PROJECT_ROOT / rel).resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{abs_path}"
        if url.startswith("sqlite:///") and not url.startswith("sqlite:////"):
            path = url.removeprefix("sqlite:///")
            if not path.startswith("/"):
                abs_path = (PROJECT_ROOT / path).resolve()
                abs_path.parent.mkdir(parents=True, exist_ok=True)
                return f"sqlite:///{abs_path}"
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
