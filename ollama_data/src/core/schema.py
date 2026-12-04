"""Cấu trúc dữ liệu chuẩn hóa dùng chung giữa các tầng Ingestion, Retrieval, Generation."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Chunk:
    """Đơn vị văn bản sau khi chia nhỏ để đánh chỉ mục."""

    id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievedItem:
    """Kết quả truy xuất chuẩn hóa từ mọi Retriever (Dense, BM25, Hybrid, Graph...)."""

    id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)
    score: float = 0.0
    scores_detail: dict[str, float] = field(default_factory=dict)
    role: str = "primary"  # "primary" | "referenced" | "adjacent"
    related_to: list[str] = field(default_factory=list)


@dataclass
class AnswerResult:
    """Kết quả đầu ra hoàn chỉnh của LegalRAGPipeline."""

    query: str
    answer: str
    sources: list[RetrievedItem] = field(default_factory=list)
    mode: str = "unknown"
    metadata: dict[str, Any] = field(default_factory=dict)
