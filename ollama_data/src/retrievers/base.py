"""Interface chuẩn cho mọi Retriever (Dense, BM25, Hybrid, GraphRAG, Advanced Graph...)."""

from abc import ABC, abstractmethod

from src.core.schema import RetrievedItem


class BaseRetriever(ABC):
    """Mọi mô hình truy xuất (kể cả adapter cho repo clone ngoài) đều kế thừa lớp này."""

    name: str = "base"

    @abstractmethod
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        raise NotImplementedError
