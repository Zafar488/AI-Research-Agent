"""
config.py
=========
Centralized configuration for the AI Research Agent.
"""

from __future__ import annotations

import os
from typing import Literal, Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator, model_validator

load_dotenv()


class ConfigError(Exception):
    """Raised when required configuration is missing or invalid."""


class Settings(BaseModel):
    """Typed, validated application settings."""

    model_provider: Literal["openai", "groq"] = Field(...)
    model_name: str = Field(...)
    openai_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    tavily_api_key: str = Field(...)
    max_search_results: int = Field(default=5, ge=1, le=20)
    llm_temperature: float = Field(default=0.3, ge=0.0, le=1.0)

    @field_validator("model_provider", mode="before")
    @classmethod
    def _normalize_provider(cls, v: str) -> str:
        if not v:
            raise ValueError("MODEL_PROVIDER is missing.")
        return v.strip().lower()

    @model_validator(mode="after")
    def _check_provider_key_present(self) -> "Settings":
        if self.model_provider == "openai" and not self.openai_api_key:
            raise ValueError(
                "MODEL_PROVIDER is 'openai' but OPENAI_API_KEY is missing."
            )
        if self.model_provider == "groq" and not self.groq_api_key:
            raise ValueError(
                "MODEL_PROVIDER is 'groq' but GROQ_API_KEY is missing."
            )
        return self


def _read_env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def load_settings() -> Settings:
    """Read environment variables and build a validated Settings object."""
    raw = {
        "model_provider": _read_env("MODEL_PROVIDER", "groq"),
        "model_name": _read_env("MODEL_NAME"),
        "openai_api_key": _read_env("OPENAI_API_KEY") or None,
        "groq_api_key": _read_env("GROQ_API_KEY") or None,
        "tavily_api_key": _read_env("TAVILY_API_KEY"),
        "max_search_results": _read_env("MAX_SEARCH_RESULTS", "5"),
        "llm_temperature": _read_env("LLM_TEMPERATURE", "0.3"),
    }

    if not raw["model_name"]:
        raise ConfigError(
            "MODEL_NAME is missing. Set it in your .env file, e.g.\n"
            "  MODEL_NAME=llama-3.3-70b-versatile   (for Groq)\n"
            "  MODEL_NAME=gpt-4o-mini                (for OpenAI)"
        )
    if not raw["tavily_api_key"]:
        raise ConfigError(
            "TAVILY_API_KEY is missing. Get a free key at "
            "https://tavily.com and add it to your .env file."
        )

    try:
        raw["max_search_results"] = int(raw["max_search_results"])
        raw["llm_temperature"] = float(raw["llm_temperature"])
    except ValueError as exc:
        raise ConfigError(
            "MAX_SEARCH_RESULTS must be an integer and LLM_TEMPERATURE "
            "must be a float. Check your .env file."
        ) from exc

    try:
        return Settings(**raw)
    except Exception as exc:
        raise ConfigError(f"Configuration error: {exc}") from exc


try:
    settings = load_settings()
except ConfigError:
    settings = None  # type: ignore[assignment]
