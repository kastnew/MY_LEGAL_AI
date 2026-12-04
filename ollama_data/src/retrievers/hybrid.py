"""Hybrid Retriever: kết hợp BM25 + Dense Vector bằng RRF Fusion và Cross-Encoder Rerank."""

from src.config import settings
from src.core.reranker import RerankerModel, get_reranker_model
from src.core.schema import RetrievedItem
from src.retrievers.base import BaseRetriever
from src.retrievers.dense import DenseRetriever
from src.retrievers.sparse import BM25Retriever


def reciprocal_rank_fusion(
    results_list: list[list[RetrievedItem]],
    k: int = settings.rrf_k,
    top_k: int = 10,
) -> list[RetrievedItem]:
    """Hợp nhất nhiều danh sách xếp hạng theo Reciprocal Rank Fusion."""
    rrf_scores: dict[str, float] = {}
    item_store: dict[str, RetrievedItem] = {}

    for results in results_list:
        for rank, item in enumerate(results, start=1):
            rrf_scores[item.id] = rrf_scores.get(item.id, 0.0) + 1.0 / (k + rank)
            if item.id not in item_store:
                item_store[item.id] = item
            else:
                item_store[item.id].scores_detail.update(item.scores_detail)

    sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)
    fused: list[RetrievedItem] = []
    for doc_id in sorted_ids[:top_k]:
        item = item_store[doc_id]
        item.scores_detail["rrf"] = rrf_scores[doc_id]
        item.score = rrf_scores[doc_id]
        fused.append(item)
    return fused


class HybridRetriever(BaseRetriever):
    name = "hybrid"

    def __init__(
        self,
        dense_retriever: DenseRetriever | None = None,
        sparse_retriever: BM25Retriever | None = None,
        reranker: RerankerModel | None = None,
        use_rerank: bool = True,
        bm25_k: int = 20,
        dense_k: int = 20,
        fusion_k: int = 10,
    ):
        self.dense_retriever = dense_retriever or DenseRetriever()
        self.sparse_retriever = sparse_retriever or BM25Retriever()
        self.use_rerank = use_rerank
        self.reranker = reranker if reranker is not None else (get_reranker_model() if use_rerank else None)
        self.bm25_k = bm25_k
        self.dense_k = dense_k
        self.fusion_k = fusion_k

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: dict | None = None,
    ) -> list[RetrievedItem]:
        bm25_results = self.sparse_retriever.retrieve(query, top_k=self.bm25_k, filters=filters)
        dense_results = self.dense_retriever.retrieve(query, top_k=self.dense_k, filters=filters)

        fused = reciprocal_rank_fusion(
            [bm25_results, dense_results],
            k=settings.rrf_k,
            top_k=self.fusion_k if self.use_rerank else top_k,
        )

        if self.use_rerank and self.reranker is not None:
            return self.reranker.rerank(query=query, candidates=fused, top_k=top_k)
        return fused[:top_k]
