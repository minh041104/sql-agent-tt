from __future__ import annotations

from typing import Any

from langchain_openai import ChatOpenAI

from src.core.configs import llm_config


class LLMProviderRuntimeError(RuntimeError):
    pass


def build_langchain_chat_model(
    *,
    provider: str,
    model: str,
    api_key: str,
    temperature: float = 0.1,
    max_tokens: int | None = None,
) -> Any:
    """Build a LangChain chat model for the selected provider.

    Imports for optional provider packages are intentionally lazy so unit tests
    and OpenAI-only deployments do not fail at import time before dependencies
    are installed.
    """
    provider = (provider or "openai").strip().lower()
    model = (model or "").strip()
    if not model:
        raise LLMProviderRuntimeError("model is required")
    if not api_key:
        raise LLMProviderRuntimeError(f"missing API key for provider {provider}")

    if provider == "openai":
        kwargs: dict[str, Any] = {
            "model": model,
            "api_key": api_key,
            "base_url": llm_config.openai_base_url,
            "temperature": temperature,
        }
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        return ChatOpenAI(**kwargs)

    if provider == "anthropic":
        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError as exc:
            raise LLMProviderRuntimeError(
                "Anthropic models require the langchain-anthropic package."
            ) from exc
        kwargs = {
            "model": model,
            "api_key": api_key,
            "temperature": temperature,
        }
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        return ChatAnthropic(**kwargs)

    if provider == "google_genai":
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
        except ImportError as exc:
            raise LLMProviderRuntimeError(
                "Gemini models require the langchain-google-genai package."
            ) from exc
        kwargs = {
            "model": model,
            "api_key": api_key,
            "temperature": temperature,
        }
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        return ChatGoogleGenerativeAI(**kwargs)

    if provider == "openrouter":
        try:
            from langchain_openrouter import ChatOpenRouter
        except ImportError as exc:
            raise LLMProviderRuntimeError(
                "OpenRouter models require the langchain-openrouter package."
            ) from exc
        kwargs = {
            "model": model,
            "api_key": api_key,
            "temperature": temperature,
        }
        if llm_config.openrouter_base_url:
            kwargs["base_url"] = llm_config.openrouter_base_url
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        return ChatOpenRouter(**kwargs)

    raise LLMProviderRuntimeError(f"unsupported LLM provider: {provider}")
