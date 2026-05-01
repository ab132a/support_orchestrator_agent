from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Support Orchestrator Agent"
    environment: str = "development"
    debug: bool = True
    database_url: str = "sqlite:///./support_orchestrator.db"
    auto_seed_demo: bool = True
    default_timezone: str = "Asia/Shanghai"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
