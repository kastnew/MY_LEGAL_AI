"""Tầng định dạng ngữ cảnh, Prompt IRAC và gọi Ollama LLM."""

from src.generation.formatter import ContextFormatter
from src.generation.llm_client import OllamaClient
from src.generation.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

__all__ = [
    "ContextFormatter",
    "OllamaClient",
    "SYSTEM_PROMPT",
    "USER_PROMPT_TEMPLATE",
]
