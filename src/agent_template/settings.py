"""Application settings, loaded from the environment."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration. Override any field via an env var (prefix ``AGENT_``)."""

    model_config = SettingsConfigDict(env_prefix="AGENT_", env_file=".env", extra="ignore")

    name: str = "agent-template"
    version: str = "0.1.0"
    host: str = "127.0.0.1"
    port: int = 8000
    log_level: str = "INFO"

    cb_failure_threshold: int = 5
    cb_recovery_timeout_s: float = 30.0

    health_check_interval_s: float = 15.0

    autonomous_enabled: bool = False
    autonomous_interval_s: float = 60.0


def get_settings() -> Settings:
    return Settings()
