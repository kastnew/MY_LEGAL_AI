"""Các chiến lược cắt nhỏ văn bản (Chunking) dùng chung cho các pipeline RAG."""

from abc import ABC, abstractmethod

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import settings
from src.core.schema import Chunk
from src.ingestion.preprocessor import article_to_text


def _base_metadata(article: dict) -> dict:
    return {
        "article_id": article.get("id", ""),
        "law_id": article.get("law_id", ""),
        "law_name": article.get("law_name", ""),
        "article_number": str(article.get("article_number", "")),
        "article_title": article.get("article_title", ""),
        "chapter": article.get("chapter") or "",
        "chapter_title": article.get("chapter_title") or "",
        "status": article.get("status", "active"),
        "effective_date": article.get("effective_date") or "",
    }


class BaseChunker(ABC):
    """Interface chung cho mọi chiến lược chunking."""

    @abstractmethod
    def chunk(self, articles: list[dict]) -> list[Chunk]:
        raise NotImplementedError


class FixedSizeChunker(BaseChunker):
    """Cắt nhỏ điều luật theo độ dài ký tự (dùng cho RAG_normal)."""

    def __init__(
        self,
        chunk_size: int = settings.chunk_size,
        chunk_overlap: int = settings.chunk_overlap,
    ):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

    def chunk(self, articles: list[dict]) -> list[Chunk]:
        chunks: list[Chunk] = []
        for article in articles:
            full_text = article_to_text(article)
            if not full_text:
                continue
            pieces = self.splitter.split_text(full_text)
            base_meta = _base_metadata(article)
            total = len(pieces)
            for idx, piece in enumerate(pieces):
                meta = {**base_meta, "chunk_index": idx, "total_chunks": total}
                chunks.append(
                    Chunk(
                        id=f"{base_meta['article_id']}_chunk_{idx}",
                        text=piece,
                        metadata=meta,
                    )
                )
        return chunks


class ArticleChunker(BaseChunker):
    """Mỗi điều luật giữ nguyên thành 1 chunk duy nhất (dùng cho RAG_HARD & GraphRAG)."""

    def chunk(self, articles: list[dict]) -> list[Chunk]:
        chunks: list[Chunk] = []
        for article in articles:
            text = article_to_text(article)
            if not text:
                continue
            meta = _base_metadata(article)
            chunk_id = meta["article_id"] or f"chunk_{abs(hash(text))}"
            chunks.append(Chunk(id=chunk_id, text=text, metadata=meta))
        return chunks
