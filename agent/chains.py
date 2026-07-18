"""
agent/chains.py
================
Builds the LLM and the LangChain "chain" that turns cleaned search
results into a structured research report.

NOTE ON OVERRIDES: `build_llm` / `build_report_chain` / `generate_report`
accept OPTIONAL override parameters (provider, model_name, temperature).
When omitted (the default), behavior is 100% identical to the original
CLI-only version - it reads from `config.settings` exactly as before.
This is purely additive so the new web API can let a user pick a
provider per-request without touching `.env` or any core logic.
"""

from __future__ import annotations

from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import Runnable

from agent.prompts import REPORT_PROMPT, format_sources_block
from agent.tools import SearchResult
import config
from utils.logger import get_logger

logger = get_logger(__name__)


class LLMError(Exception):
    """Raised when the LLM cannot be created or fails to respond."""


def build_llm(
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> BaseChatModel:
    """Construct the chat model. Uses config.settings unless overrides are given."""
    if config.settings is None:
        raise LLMError("Configuration failed to load. Check your .env file.")

    settings = config.settings
    provider = (provider or settings.model_provider).lower()
    model_name = model_name or settings.model_name
    temperature = settings.llm_temperature if temperature is None else temperature

    logger.info("Building LLM for provider=%s model=%s", provider, model_name)

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        if not settings.openai_api_key:
            raise LLMError("OPENAI_API_KEY is missing. Add it to your .env file.")

        return ChatOpenAI(
            model=model_name,
            api_key=settings.openai_api_key,
            temperature=temperature,
        )

    if provider == "groq":
        from langchain_groq import ChatGroq

        if not settings.groq_api_key:
            raise LLMError("GROQ_API_KEY is missing. Add it to your .env file.")

        return ChatGroq(
            model=model_name,
            api_key=settings.groq_api_key,
            temperature=temperature,
        )

    raise LLMError(
        f"Unknown provider '{provider}'. Must be 'openai' or 'groq'."
    )


def build_report_chain(
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> Runnable:
    llm = build_llm(provider=provider, model_name=model_name, temperature=temperature)
    return REPORT_PROMPT | llm | StrOutputParser()


def generate_report(
    topic: str,
    sources: list[SearchResult],
    provider: Optional[str] = None,
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> str:
    chain = build_report_chain(provider=provider, model_name=model_name, temperature=temperature)
    sources_block = format_sources_block(sources)

    try:
        return chain.invoke({"topic": topic, "sources_block": sources_block})
    except Exception as exc:
        logger.error("LLM report generation failed: %s", exc)
        raise LLMError(
            "The AI model failed to generate the report. This is usually "
            "caused by an invalid API key, an unsupported model for "
            "your provider, or a temporary rate limit."
        ) from exc
