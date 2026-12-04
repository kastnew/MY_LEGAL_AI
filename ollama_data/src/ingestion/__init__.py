"""Tầng xử lý dữ liệu thô, tiền xử lý tiếng Việt và chia chunk."""

from src.ingestion.chunker import ArticleChunker, BaseChunker, FixedSizeChunker
from src.ingestion.loader import load_articles, merge_raw_articles
from src.ingestion.preprocessor import (
    article_to_text,
    detect_actor_focus,
    extract_article_references,
    tokenize_vietnamese,
)

__all__ = [
    "load_articles",
    "merge_raw_articles",
    "article_to_text",
    "tokenize_vietnamese",
    "extract_article_references",
    "detect_actor_focus",
    "BaseChunker",
    "FixedSizeChunker",
    "ArticleChunker",
]
