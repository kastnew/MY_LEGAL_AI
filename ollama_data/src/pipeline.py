"""Pipeline điều phối chung cho mọi chế độ RAG (Normal, Hard, GraphRAG, Advanced Graph)."""

import time

from src.core.schema import AnswerResult
from src.generation.formatter import ContextFormatter
from src.generation.llm_client import OllamaClient
from src.retrievers.base import BaseRetriever


class LegalRAGPipeline:
    """Pipeline thống nhất: Query -> Retriever -> ContextFormatter -> OllamaClient -> AnswerResult."""

    def __init__(
        self,
        retriever: BaseRetriever,
        llm_client: OllamaClient | None = None,
        formatter_style: str = "auto",
    ):
        self.retriever = retriever
        self.llm_client = llm_client or OllamaClient()
        self.formatter_style = formatter_style

    def run(
        self,
        query: str,
        top_k: int = 5,
        filters: dict | None = None,
        verbose: bool = True,
    ) -> AnswerResult:
        if filters is None:
            filters = {"status": "active"}

        t0 = time.perf_counter()
        retrieved = self.retriever.retrieve(query=query, top_k=top_k, filters=filters)
        retrieval_ms = (time.perf_counter() - t0) * 1000

        if not retrieved:
            return AnswerResult(
                query=query,
                answer="Không tìm thấy điều luật liên quan.",
                sources=[],
                mode=self.retriever.name,
                metadata={"retrieval_ms": retrieval_ms, "generation_ms": 0.0},
            )

        if verbose:
            print(f"[{self.retriever.name}] Tìm thấy {len(retrieved)} điều luật ({retrieval_ms:.1f} ms):")
            for item in retrieved:
                meta = item.metadata
                print(
                    f"  - Điều {meta.get('article_number')} ({meta.get('law_name')}) "
                    f"[{item.role}] score={item.score:.4f}"
                )

        llm_items = (
            self.retriever.order_for_llm(retrieved)
            if hasattr(self.retriever, "order_for_llm")
            else retrieved
        )
        context = ContextFormatter.format(llm_items, style=self.formatter_style)

        t1 = time.perf_counter()
        answer = self.llm_client.generate_irac(query=query, context=context)
        generation_ms = (time.perf_counter() - t1) * 1000

        return AnswerResult(
            query=query,
            answer=answer,
            sources=retrieved,
            mode=self.retriever.name,
            metadata={
                "model": self.llm_client.model_name,
                "retrieval_ms": round(retrieval_ms, 2),
                "generation_ms": round(generation_ms, 2),
            },
        )
