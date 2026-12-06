"""Tầng định dạng ngữ cảnh, Prompt IRAC và gọi Ollama LLM."""

from importlib import import_module

_LAZY_IMPORTS = {
    "ContextFormatter": ("src.generation.formatter", "ContextFormatter"),
    "OllamaClient": ("src.generation.llm_client", "OllamaClient"),
    "SYSTEM_PROMPT": ("src.generation.prompts", "SYSTEM_PROMPT"),
    "USER_PROMPT_TEMPLATE": ("src.generation.prompts", "USER_PROMPT_TEMPLATE"),
}

__all__ = [
    "ContextFormatter",
    "OllamaClient",
    "SYSTEM_PROMPT",
    "USER_PROMPT_TEMPLATE",
]


def __getattr__(name: str):
    if name in _LAZY_IMPORTS:
        module_name, attr_name = _LAZY_IMPORTS[name]
        return getattr(import_module(module_name), attr_name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
