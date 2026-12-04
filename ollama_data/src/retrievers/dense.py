"""Dense Vector Retriever (dùng cho RAG_normal và làm thành phần cho Hybrid/GraphRAG)."""

from src.core.embeddings import EmbeddingModel, get_embedding_model
from src.core.schema import RetrievedItem
from src.retrievers.base import BaseRetriever
from src.stores.vector_store import ChromaDBManager


class DenseRetriever(BaseRetriever):
    name = "dense"

    def __init__(
        self,
        vector_store: ChromaDBManager | None = None,
        embedding_model: EmbeddingModel | None = None,
    ):
        self.vector_store = vector_store or ChromaDBManager()
        self.embedding_model = embedding_model or get_embedding_model()

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        query_emb = self.embedding_model.encode_query(query)
        return self.vector_store.query(
            query_embedding=query_emb,
            top_k=top_k,
            filters=filters,
        )
