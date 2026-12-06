"""Tầng xử lý dữ liệu thô, tiền xử lý tiếng Việt và chia chunk."""

from importlib import import_module

_LAZY_IMPORTS = {
    "ArticleChunker": ("src.ingestion.chunker", "ArticleChunker"),
    "BaseChunker": ("src.ingestion.chunker", "BaseChunker"),
    "FixedSizeChunker": ("src.ingestion.chunker", "FixedSizeChunker"),
    "load_articles": ("src.ingestion.loader", "load_articles"),
    "merge_raw_articles": ("src.ingestion.loader", "merge_raw_articles"),
    "article_to_text": ("src.ingestion.preprocessor", "article_to_text"),
    "detect_actor_focus": ("src.ingestion.preprocessor", "detect_actor_focus"),
    "extract_article_references": ("src.ingestion.preprocessor", "extract_article_references"),
    "extract_article_references_with_law": ("src.ingestion.preprocessor", "extract_article_references_with_law"),
    "tokenize_vietnamese": ("src.ingestion.preprocessor", "tokenize_vietnamese"),
}

__all__ = [
    "load_articles",
    "merge_raw_articles",
    "article_to_text",
    "tokenize_vietnamese",
    "extract_article_references",
    "extract_article_references_with_law",
    "detect_actor_focus",
    "BaseChunker",
    "FixedSizeChunker",
    "ArticleChunker",
]


def __getattr__(name: str):
    if name in _LAZY_IMPORTS:
        module_name, attr_name = _LAZY_IMPORTS[name]
        return getattr(import_module(module_name), attr_name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
