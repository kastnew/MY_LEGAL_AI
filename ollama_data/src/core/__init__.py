"""Core data schemas, embedding, and reranker wrappers."""

from importlib import import_module

_LAZY_IMPORTS = {
    "EmbeddingModel": ("src.core.embeddings", "EmbeddingModel"),
    "get_embedding_model": ("src.core.embeddings", "get_embedding_model"),
    "RerankerModel": ("src.core.reranker", "RerankerModel"),
    "get_reranker_model": ("src.core.reranker", "get_reranker_model"),
    "AnswerResult": ("src.core.schema", "AnswerResult"),
    "Chunk": ("src.core.schema", "Chunk"),
    "RetrievedItem": ("src.core.schema", "RetrievedItem"),
}

__all__ = [
    "Chunk",
    "RetrievedItem",
    "AnswerResult",
    "EmbeddingModel",
    "get_embedding_model",
    "RerankerModel",
    "get_reranker_model",
]


def __getattr__(name: str):
    if name in _LAZY_IMPORTS:
        module_name, attr_name = _LAZY_IMPORTS[name]
        return getattr(import_module(module_name), attr_name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
