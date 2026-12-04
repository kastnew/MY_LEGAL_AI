"""Sparse Keyword Retriever sử dụng BM25Okapi tiếng Việt."""

from src.core.schema import RetrievedItem
from src.retrievers.base import BaseRetriever
from src.stores.bm25_store import BM25Store


class BM25Retriever(BaseRetriever):
    name = "bm25"

    def __init__(self, bm25_store: BM25Store | None = None):
        self.bm25_store = bm25_store or BM25Store()

    def retrieve(
        self,
        query: str,
        top_k: int = 20,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        return self.bm25_store.search(query=query, top_k=top_k, filters=filters)
