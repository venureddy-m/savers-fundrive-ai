"""Typed runtime configuration, loaded from FUNDRIVE_* environment variables.

No environment-specific values (accounts, regions, endpoints) are hardcoded here;
deployed values are injected by infrastructure.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["local", "dev", "test", "uat", "prod"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FUNDRIVE_", extra="ignore", frozen=True)

    env: Environment = "local"
    app_version: str = "0.1.0"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    @property
    def is_local(self) -> bool:
        return self.env == "local"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
