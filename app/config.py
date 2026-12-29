"""Configuration settings for the Service."""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR"]


class Settings(BaseSettings):
    """Application configuration settings."""

    app_name: str = Field(default="T-Shirt Weather Service")
    app_version: str = Field(default="0.1.0")
    debug: bool = Field(default=False)
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8080)
    log_level: LogLevel = Field(default="INFO")

    # Weather API settings
    weather_api_base_url: str = Field(default="https://api.open-meteo.com/v1")
    # Seconds Open-Meteo can go without responding before the app returns an error. Kept well
    # under the Lambda's timeout, so the app can answer before it is stopped.
    weather_api_timeout: int = Field(default=10)

    # Health check settings
    health_check_timeout: int = Field(default=5)

    # User that requests belong to on a local server, where nobody can sign in. Ignored behind API
    # Gateway, so it cannot bypass sign-in once deployed.
    local_user_id: str = Field(default="")

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False
    )


settings = Settings()
